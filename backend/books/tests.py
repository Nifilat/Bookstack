from django.test import TestCase

from .models import Book


def make_book(**overrides):
    fields = {
        'title': 'Saltwater',
        'author': 'Katy Hays',
        'description': 'A family secret on Capri.',
        'cover_image': 'https://example.com/cover.jpg',
        'rating': '3.66',
        'genre': 'Mystery',
    }
    return Book.objects.create(**{**fields, **overrides})


class BookListTests(TestCase):
    def test_pages_hold_eight_books_without_repeats(self):
        for n in range(10):
            make_book(title=f'Book {n}')

        first = self.client.get('/api/books/').json()
        second = self.client.get('/api/books/?page=2').json()

        self.assertEqual(first['count'], 10)
        self.assertEqual(len(first['results']), 8)
        ids = [book['id'] for book in first['results'] + second['results']]
        self.assertEqual(len(set(ids)), 10)

    def test_genre_filter_ignores_case(self):
        make_book()
        make_book(title='Ambush', genre='Christian')

        results = self.client.get('/api/books/?genre=mystery').json()['results']

        self.assertEqual([book['title'] for book in results], ['Saltwater'])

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
        make_book(title='Ambush', author='Colleen Coble', description='A thriller.')

        for query in ('saltwater', 'HAYS', 'capri'):
            with self.subTest(query=query):
                results = self.client.get('/api/books/search/', {'q': query}).json()
                self.assertEqual([book['title'] for book in results], ['Saltwater'])

    def test_empty_search_returns_nothing(self):
        make_book()
        self.assertEqual(self.client.get('/api/books/search/').json(), [])


class GenreAndRecommendationTests(TestCase):
    def test_genres_are_sorted_and_unique(self):
        for genre in ('Mystery', 'Art', 'Mystery'):
            make_book(genre=genre)
        self.assertEqual(self.client.get('/api/books/genres/').json(), ['Art', 'Mystery'])

    def test_recommendations_are_six_different_books(self):
        for n in range(8):
            make_book(title=f'Book {n}')
        ids = [book['id'] for book in self.client.get('/api/books/recommendations/').json()]
        self.assertEqual(len(ids), 6)
        self.assertEqual(len(set(ids)), 6)


class StarterBooksTests(TestCase):
    fixtures = ['books.json']

    def test_new_books_can_be_added_after_loading(self):
        self.assertEqual(Book.objects.count(), 13)
        self.assertEqual(make_book().id, 14)
