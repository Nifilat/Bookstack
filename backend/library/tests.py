from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from books.tests import make_book

from .models import SavedBook

User = get_user_model()


class MyBooksTests(TestCase):
    def setUp(self):
        self.ada = User.objects.create_user('ada@example.com')
        self.book = make_book()
        self.client.force_login(self.ada)

    def save(self, book=None, client=None, **details):
        return (client or self.client).put(
            reverse('my-book', args=[(book or self.book).id]), details, content_type='application/json'
        )

    def saved(self, book=None):
        return self.client.get(reverse('my-book', args=[(book or self.book).id])).json()['saved']

    def test_save_change_rate_and_remove(self):
        self.assertIsNone(self.saved())

        self.assertEqual(self.save(status='want_to_read').status_code, 200)
        self.assertEqual(self.saved(), {'status': 'want_to_read', 'rating': None})

        self.save(status='finished')
        self.save(rating=5)
        self.assertEqual(self.saved(), {'status': 'finished', 'rating': 5})

        self.save(rating=None)
        self.assertEqual(self.saved(), {'status': 'finished', 'rating': None})
        self.assertEqual(SavedBook.objects.count(), 1)

        self.assertEqual(self.client.delete(reverse('my-book', args=[self.book.id])).status_code, 204)
        self.assertIsNone(self.saved())

    def test_list_shows_latest_change_first_with_book_details(self):
        other = make_book(title='Gothictown')
        self.save(status='reading')
        self.save(other, status='finished')
        self.save(rating=4)

        entries = self.client.get(reverse('my-books')).json()
        self.assertEqual([entry['book']['title'] for entry in entries], ['Saltwater', 'Gothictown'])
        self.assertEqual(entries[0]['book']['author'], 'Katy Hays')
        self.assertEqual(entries[0]['rating'], 4)

    def test_list_query_count_does_not_grow(self):
        for number in range(6):
            self.save(make_book(title=f'Book {number}'), status='reading')
        with self.assertNumQueries(5):  # session, reader, saved books, credits, authors
            self.client.get(reverse('my-books'))

    def test_rejects_bad_details_and_unknown_books(self):
        self.assertEqual(self.save().status_code, 400)
        for details in ({'status': 'burned'}, {'status': 'finished', 'rating': 6}, {'status': 'finished', 'rating': 0}):
            with self.subTest(details=details):
                self.assertEqual(self.save(**details).status_code, 400)
        self.book.id = 9999
        self.assertEqual(self.save(status='reading').status_code, 404)
        self.assertFalse(SavedBook.objects.exists())

    def test_readers_only_reach_their_own_books(self):
        self.save(status='reading', rating=3)
        bob = Client()
        bob.force_login(User.objects.create_user('bob@example.com'))
        url = reverse('my-book', args=[self.book.id])

        self.assertEqual(bob.get(reverse('my-books')).json(), [])
        self.assertIsNone(bob.get(url).json()['saved'])
        bob.delete(url)
        self.save(client=bob, status='finished', user=self.ada.id)
        self.assertEqual(self.saved(), {'status': 'reading', 'rating': 3})

    def test_visitors_must_sign_in(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse('my-books')).status_code, 403)
        self.assertEqual(self.save(status='reading').status_code, 403)

    def test_changes_need_the_token_from_our_site(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.ada)
        self.assertEqual(self.save(client=client, status='reading').status_code, 403)
