import csv
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils.text import slugify

from books.models import Author, Book, Credit, Genre
from books.open_library import OpenLibrary, clean_description, is_english

# Open Library's titles, names, years and subjects vary by edition, so ours are picked by hand.
# A description or cover here is used where Open Library's is missing or from an unsuitable edition.
CATALOGUE = Path(__file__).resolve().parents[2] / 'catalogue.csv'

MIN_DESCRIPTION = 100
MIN_PAGES = 60  # shorter counts are often an extract or a single issue


def read_catalogue(path=CATALOGUE):
    with open(path, newline='', encoding='utf-8') as file:
        return [
            {
                'id': row['open_library_id'],
                'title': row['title'],
                'authors': row['authors'].split(';'),
                'year': int(row['year']) if row['year'] else None,
                'genres': row['genres'].split(';'),
                'description': row['description'],
                'cover': row['cover_id'],
            }
            for row in csv.DictReader(file)
        ]


class Command(BaseCommand):
    help = 'Adds the books in catalogue.csv, with details from Open Library. Safe to run again.'

    def handle(self, *args, **options):
        library = OpenLibrary()
        entries = read_catalogue()
        details = library.details([entry['id'] for entry in entries])
        descriptions = dict(
            Book.objects.exclude(open_library_id=None).values_list('open_library_id', 'description')
        )

        saved = 0
        for entry in entries:
            doc = details.get(entry['id'], {})
            cover = entry['cover'] or doc.get('cover_i')
            description = (
                entry['description']
                or clean_description(descriptions.get(entry['id'], ''))
                or library.description(entry['id'])
            )
            if problem := self.find_problem(cover, doc, description):
                self.stderr.write(f"Skipped {entry['title']} ({entry['id']}): {problem}")
                continue
            self.save_book(entry, cover, doc, description)
            saved += 1
        self.stdout.write(f'{saved} books saved')

    def find_problem(self, cover, doc, description):
        if not cover:
            return 'no cover'
        if not doc.get('ratings_average'):
            return 'no rating'
        if len(description) < MIN_DESCRIPTION:
            return 'description too short'
        if not is_english(description):
            return 'description not in English'

    @transaction.atomic
    def save_book(self, entry, cover, doc, description):
        pages = doc.get('number_of_pages_median') or 0
        book, _ = Book.objects.update_or_create(
            open_library_id=entry['id'],
            defaults={
                'title': entry['title'],
                'description': description,
                'cover_image': f"https://covers.openlibrary.org/b/id/{cover}-L.jpg",
                'rating': round(doc['ratings_average'], 2),
                'published_year': entry['year'],
                'pages': pages if pages >= MIN_PAGES else None,
                'readers': doc.get('readinglog_count', 0),
            },
        )
        book.genres.set([self.get_genre(name) for name in entry['genres']])
        book.credits.all().delete()
        for position, name in enumerate(entry['authors']):
            Credit.objects.create(book=book, author=self.get_author(name), position=position)

    def get_genre(self, name):
        return Genre.objects.get_or_create(slug=slugify(name), defaults={'name': name})[0]

    def get_author(self, name):
        return Author.objects.get_or_create(slug=slugify(name, allow_unicode=True), defaults={'name': name})[0]
