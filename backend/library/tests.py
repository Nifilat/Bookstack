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
        self.assertIn('genres', entries[0]['book'])

    def test_list_query_count_does_not_grow(self):
        for number in range(6):
            self.save(make_book(title=f'Book {number}'), status='reading')
        with self.assertNumQueries(6):  # session, reader, saved books, credits, authors, genres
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


class RecommendationTests(TestCase):
    def setUp(self):
        self.ada = User.objects.create_user('ada@example.com')
        self.client.force_login(self.ada)
        self.dune = make_book('Dune', ['Frank Herbert'], ['Science Fiction', 'Classics'])
        self.emma = make_book('Emma', ['Jane Austen'], ['Romance', 'Classics'])
        self.foundation = make_book('Foundation', ['Isaac Asimov'], ['Science Fiction', 'Classics'])
        self.neuromancer = make_book('Neuromancer', ['William Gibson'], ['Science Fiction'])
        self.persuasion = make_book('Persuasion', ['Jane Austen'], ['Romance', 'Classics'])
        self.gothictown = make_book('Gothictown', ['Emily Carpenter'], ['Horror'])

    def save(self, book, status='finished', rating=None):
        SavedBook.objects.create(user=self.ada, book=book, status=status, rating=rating)

    def suggested(self):
        entries = self.client.get(reverse('my-recommendations')).json()
        return {entry['book']['title']: entry['because'] for entry in entries}

    def test_suggests_similar_books_and_says_why(self):
        self.save(self.dune, rating=5)
        suggested = self.suggested()
        self.assertEqual(list(suggested)[0], 'Foundation')
        self.assertEqual(suggested['Foundation'], 'Dune')
        self.assertNotIn('Dune', suggested)
        self.assertNotIn('Gothictown', suggested)

    def test_a_low_rating_steers_away(self):
        self.save(self.dune, rating=5)
        self.save(self.emma, rating=1)
        suggested = self.suggested()
        self.assertIn('Neuromancer', suggested)
        self.assertNotIn('Persuasion', suggested)

    def test_being_old_is_not_enough_to_be_similar(self):
        self.save(self.emma, rating=5)
        suggested = self.suggested()
        self.assertEqual(list(suggested)[0], 'Persuasion')
        make_book('Middlemarch Again', ['George Eliot'], ['Romance'])
        self.assertLess(list(self.suggested()).index('Middlemarch Again'), 2)

    def test_reasons_are_spread_between_equally_similar_books(self):
        self.save(self.neuromancer, rating=5)
        self.save(make_book('Artemis', ['Andy Weir'], ['Science Fiction']), rating=5)
        for number in range(4):
            make_book(f'Space {number}', [f'Author {number}'], ['Science Fiction'])
        self.assertEqual(set(self.suggested().values()), {'Neuromancer', 'Artemis'})

    def test_only_low_ratings_or_nothing_saved_gives_no_suggestions(self):
        self.assertEqual(self.suggested(), {})
        self.save(self.dune, rating=1)
        self.assertEqual(self.suggested(), {})

    def test_never_more_than_two_books_by_one_author(self):
        for number in range(4):
            make_book(f'Asimov {number}', ['Isaac Asimov'], ['Science Fiction'])
        self.save(self.foundation, rating=5)
        self.assertEqual(sum(title.startswith('Asimov') for title in self.suggested()), 2)

    def test_query_count_does_not_grow(self):
        self.save(self.dune, rating=5)
        for number in range(6):
            make_book(f'Space {number}', [f'Author {number}'], ['Science Fiction'])
        with self.assertNumQueries(7):  # session, reader, saved books, books, genres, credits, authors
            self.suggested()

    def test_visitors_must_sign_in(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse('my-recommendations')).status_code, 403)
