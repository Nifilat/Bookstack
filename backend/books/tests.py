from django.core.management import call_command
from django.test import TestCase
from django.utils.text import slugify

from .models import Author, Book, Credit, Genre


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
