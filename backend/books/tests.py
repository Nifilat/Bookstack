from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.test import SimpleTestCase, TestCase
from django.utils.text import slugify

from .management.commands.import_books import read_catalogue
from .models import Author, Book, Credit, Genre
from .open_library import clean_description, is_english

SUMMARY = 'The story of a girl who finds a map in the attic and follows it to the sea, with her brother and a dog. ' * 2


def make_book(title='Saltwater', authors=('Katy Hays',), genres=('Mystery',), **overrides):
    fields = {
        'title': title,
        'description': 'A family secret on Capri.',
        'cover_image': 'https://example.com/cover.jpg',
        'rating': '3.66',
    }
    book = Book.objects.create(**{**fields, **overrides})
    for position, name in enumerate(authors):
        author, _ = Author.objects.get_or_create(slug=slugify(name), defaults={'name': name})
        Credit.objects.create(book=book, author=author, position=position)
    for name in genres:
        genre, _ = Genre.objects.get_or_create(slug=slugify(name), defaults={'name': name})
        book.genres.add(genre)
    return book


class BookListTests(TestCase):
    def titles(self, url):
        return [book['title'] for book in self.client.get(url).json()['results']]

    def test_pages_hold_eight_books_without_repeats(self):
        for n in range(10):
            make_book(f'Book {n}')

        first = self.client.get('/api/books/').json()
        second = self.client.get('/api/books/?page=2').json()

        self.assertEqual(first['count'], 10)
        self.assertEqual(len(first['results']), 8)
        ids = [book['id'] for book in first['results'] + second['results']]
        self.assertEqual(len(set(ids)), 10)

    def test_popular_books_come_first(self):
        make_book('Quiet', readers=1)
        make_book('Loved', readers=900)
        self.assertEqual(self.titles('/api/books/'), ['Loved', 'Quiet'])

    def test_genre_filter_accepts_names_and_slugs(self):
        make_book()
        make_book('Very Bad at Math', genres=['Graphic Novels'])

        for genre in ('Graphic Novels', 'graphic novels', 'graphic-novels'):
            with self.subTest(genre=genre):
                self.assertEqual(self.titles(f'/api/books/?genre={genre}'), ['Very Bad at Math'])

    def test_author_filter(self):
        make_book()
        make_book('Ambush', authors=['Colleen Coble'])
        self.assertEqual(self.titles('/api/books/?author=colleen-coble'), ['Ambush'])

    def test_book_lists_authors_in_order_and_every_genre(self):
        book = make_book('Good Omens', authors=['Terry Pratchett', 'Neil Gaiman'], genres=['Horror', 'Fantasy'])

        data = self.client.get(f'/api/books/{book.id}/').json()

        self.assertEqual(data['author'], 'Terry Pratchett, Neil Gaiman')
        self.assertEqual(data['genres'], ['Fantasy', 'Horror'])
        self.assertEqual(data['genre'], 'Fantasy')

    def test_query_count_does_not_grow_with_the_page(self):
        for n in range(8):
            make_book(f'Book {n}', authors=[f'Author {n}'])
        # count, books, credits, authors, genres
        with self.assertNumQueries(5):
            self.client.get('/api/books/')

    def test_unknown_book_returns_404(self):
        self.assertEqual(self.client.get('/api/books/999/').status_code, 404)


class ReadOnlyTests(TestCase):
    def test_visitors_cannot_change_books(self):
        book = make_book()
        url = f'/api/books/{book.id}/'
        body = {'title': 'Changed'}

        self.assertEqual(self.client.post('/api/books/', body).status_code, 403)
        for method in (self.client.put, self.client.patch):
            response = method(url, body, content_type='application/json')
            self.assertEqual(response.status_code, 403)
        self.assertEqual(self.client.delete(url).status_code, 403)

        book.refresh_from_db()
        self.assertEqual(book.title, 'Saltwater')
        self.assertEqual(Book.objects.count(), 1)


class SearchTests(TestCase):
    def test_matches_title_author_and_description(self):
        make_book()
        make_book('Ambush', authors=['Colleen Coble'], description='A thriller.')

        for query in ('saltwater', 'HAYS', 'capri'):
            with self.subTest(query=query):
                results = self.client.get('/api/books/search/', {'q': query}).json()
                self.assertEqual([book['title'] for book in results], ['Saltwater'])

    def test_book_matching_through_two_authors_appears_once(self):
        make_book('The Talisman', authors=['Stephen King', 'King Straub'])
        self.assertEqual(len(self.client.get('/api/books/search/?q=king').json()), 1)

    def test_empty_search_returns_nothing(self):
        make_book()
        for query in ('', '   '):
            self.assertEqual(self.client.get('/api/books/search/', {'q': query}).json(), [])


class GenreAuthorAndRecommendationTests(TestCase):
    def test_genres_are_sorted_unique_and_have_books(self):
        for genre in ('Mystery', 'Art', 'Mystery'):
            make_book(genres=[genre])
        Genre.objects.create(name='Empty', slug='empty')
        self.assertEqual(self.client.get('/api/books/genres/').json(), ['Art', 'Mystery'])

    def test_popular_authors_are_ranked_by_readers(self):
        make_book('One', authors=['Ada'], readers=5)
        make_book('Two', authors=['Ada'], readers=5)
        make_book('Three', authors=['Bola'], readers=50)
        self.assertEqual(self.client.get('/api/books/authors/').json(), [
            {'name': 'Bola', 'slug': 'bola', 'book_count': 1},
            {'name': 'Ada', 'slug': 'ada', 'book_count': 2},
        ])

    def test_recommendations_are_six_different_books(self):
        for n in range(8):
            make_book(f'Book {n}')
        ids = [book['id'] for book in self.client.get('/api/books/recommendations/').json()]
        self.assertEqual(len(ids), 6)
        self.assertEqual(len(set(ids)), 6)


class StarterBooksTests(TestCase):
    fixtures = ['books.json']

    def test_new_books_can_be_added_after_loading(self):
        self.assertEqual(Book.objects.count(), 13)
        self.assertEqual(make_book().id, 14)


class DescriptionTests(SimpleTestCase):
    def test_drops_notes_after_the_summary(self):
        for ending in (
            '\r\n\r\n----------\r\nAlso contained in:\r\n- [Omnibus](https://example.com)',
            '\n\n([source][1])\n\n  [1]: https://example.com',
            '\n\nContains:\n- Another book',
        ):
            with self.subTest(ending=ending):
                self.assertEqual(clean_description(f'A good book.{ending}'), 'A good book.')

    def test_drops_source_notes_inside_the_text(self):
        for text in (
            'A good book. (Source: Wikipedia)', 'A good book. - Publisher.', 'A good\\[3\\] book.',
            'From wikipedia:  A good book.', 'A good book.--From publisher description.',
            'A good book. This description comes from the publisher.',
        ):
            with self.subTest(text=text):
                self.assertEqual(clean_description(text), 'A good book.')

    def test_keeps_link_text_and_removes_formatting(self):
        self.assertEqual(
            clean_description('**Bold** and *soft*, by [Ada](https://example.com).'), 'Bold and soft, by Ada.'
        )

    def test_recognises_english(self):
        self.assertTrue(is_english(SUMMARY))
        self.assertFalse(is_english('La historia de una niña que encuentra un mapa y lo sigue hasta el mar.'))


class CatalogueTests(SimpleTestCase):
    def test_every_entry_is_complete_and_listed_once(self):
        entries = read_catalogue()
        ids = [entry['id'] for entry in entries]
        self.assertEqual(len(ids), len(set(ids)))
        for entry in entries:
            with self.subTest(title=entry['title']):
                self.assertRegex(entry['id'], r'^OL\d+W$')
                self.assertTrue(entry['title'] and all(entry['authors']) and all(entry['genres']))


class ImportBooksTests(TestCase):
    entry = {
        'id': 'OL1W', 'title': 'Good Omens', 'authors': ['Terry Pratchett', 'Neil Gaiman'],
        'year': 1990, 'genres': ['Fantasy'], 'description': '', 'cover': '',
    }
    doc = {'cover_i': 7, 'ratings_average': 4.256, 'readinglog_count': 90, 'number_of_pages_median': 288}

    def run_import(self, entry=None, doc=None, description=SUMMARY):
        command = 'books.management.commands.import_books'
        with patch(f'{command}.OpenLibrary') as library, patch(f'{command}.read_catalogue') as catalogue:
            catalogue.return_value = [entry or self.entry]
            library.return_value.details.return_value = {'OL1W': self.doc if doc is None else doc}
            library.return_value.description.return_value = description
            errors = StringIO()
            call_command('import_books', stdout=StringIO(), stderr=errors)
            return library.return_value, errors.getvalue()

    def test_saves_our_details_with_open_library_ratings(self):
        self.run_import()

        book = Book.objects.get()
        self.assertEqual([credit.author.name for credit in book.credits.all()], ['Terry Pratchett', 'Neil Gaiman'])
        self.assertEqual([genre.name for genre in book.genres.all()], ['Fantasy'])
        self.assertEqual((str(book.rating), book.readers, book.pages, book.published_year), ('4.26', 90, 288, 1990))

    def test_running_again_applies_corrections_without_duplicates(self):
        self.run_import()
        library, _ = self.run_import({**self.entry, 'authors': ['Neil Gaiman'], 'genres': ['Horror']})

        book = Book.objects.get()
        self.assertEqual([credit.author.name for credit in book.credits.all()], ['Neil Gaiman'])
        self.assertEqual([genre.name for genre in book.genres.all()], ['Horror'])
        library.description.assert_not_called()

    def test_our_description_replaces_open_librarys(self):
        self.run_import()
        ours = f'Ours. {SUMMARY}'
        library, _ = self.run_import({**self.entry, 'description': ours})

        self.assertEqual(Book.objects.get().description, ours)
        library.description.assert_not_called()

    def test_our_cover_replaces_open_librarys(self):
        self.run_import({**self.entry, 'cover': '42'})

        self.assertEqual(Book.objects.get().cover_image, 'https://covers.openlibrary.org/b/id/42-L.jpg')

    def test_reports_books_it_cannot_use(self):
        for problem, arguments in {
            'no cover': {'doc': {**self.doc, 'cover_i': None}},
            'no rating': {'doc': {**self.doc, 'ratings_average': None}},
            'description too short': {'description': 'Too short.'},
        }.items():
            with self.subTest(problem=problem):
                _, errors = self.run_import(**arguments)
                self.assertIn(problem, errors)
                self.assertFalse(Book.objects.exists())
