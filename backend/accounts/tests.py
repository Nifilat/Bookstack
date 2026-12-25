from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from .models import LoginAttempt

User = get_user_model()
PASSWORD = 'quiet-harbour-lamp-42'


class AccountTestCase(TestCase):
    def post(self, name, data=None, client=None, **headers):
        return (client or self.client).post(
            reverse(name), data or {}, content_type='application/json', headers=headers
        )

    def sign_up(self, **overrides):
        return self.post('sign-up', {'name': 'Ada', 'email': 'ada@example.com', 'password': PASSWORD, **overrides})

    def current(self):
        return self.client.get(reverse('account')).json()['account']


class SignUpTests(AccountTestCase):
    def test_creates_the_account_and_signs_in(self):
        response = self.sign_up()

        self.assertEqual(response.status_code, 201)
        self.assertEqual(self.current()['name'], 'Ada')
        self.assertEqual(self.current()['email'], 'ada@example.com')
        self.assertTrue(User.objects.get().check_password(PASSWORD))
        self.assertTrue(response.cookies['sessionid']['httponly'])

    def test_never_returns_or_stores_the_password(self):
        response = self.sign_up()
        self.assertNotIn('password', response.json()['account'])
        self.assertNotIn(PASSWORD, User.objects.get().password)

    def test_same_email_in_other_letters_is_taken(self):
        self.sign_up()
        response = self.sign_up(email='ADA@Example.com')
        self.assertEqual(response.status_code, 400)
        self.assertIn('email', response.json())
        self.assertEqual(User.objects.count(), 1)

    def test_rejects_weak_passwords_and_missing_details(self):
        for field, value in (
            ('password', 'short'), ('password', 'password123'), ('password', '9182736450'),
            ('password', 'ada@example.com'), ('name', ' '), ('email', 'not-an-email'),
        ):
            with self.subTest(field=field, value=value):
                response = self.sign_up(**{field: value})
                self.assertEqual(response.status_code, 400)
                self.assertIn(field, response.json())
        self.assertFalse(User.objects.exists())

    def test_visitors_cannot_make_themselves_staff(self):
        self.sign_up(is_staff=True, is_superuser=True)
        user = User.objects.get()
        self.assertFalse(user.is_staff or user.is_superuser)


class LogInTests(AccountTestCase):
    def setUp(self):
        User.objects.create_user('ada@example.com', 'ada@example.com', PASSWORD, first_name='Ada')

    def log_in(self, email='ada@example.com', password=PASSWORD):
        return self.post('log-in', {'email': email, 'password': password})

    def test_logs_in_and_out(self):
        self.assertIsNone(self.current())
        self.assertEqual(self.log_in(email='Ada@Example.com').status_code, 200)
        self.assertEqual(self.current()['name'], 'Ada')
        self.assertEqual(self.post('log-out').status_code, 204)
        self.assertIsNone(self.current())

    def test_wrong_password_and_unknown_email_look_the_same(self):
        wrong, unknown = self.log_in(password='nope'), self.log_in(email='bob@example.com')
        self.assertEqual((wrong.status_code, wrong.json()), (unknown.status_code, unknown.json()))
        self.assertEqual(wrong.status_code, 400)

    def test_repeated_wrong_guesses_are_blocked_for_a_while(self):
        for _ in range(LoginAttempt.LIMIT):
            self.assertEqual(self.log_in(password='nope').status_code, 400)
        self.assertEqual(self.log_in().status_code, 429)

        LoginAttempt.objects.update(created_at=timezone.now() - LoginAttempt.WINDOW - timedelta(seconds=1))
        self.assertEqual(self.log_in().status_code, 200)
        self.assertFalse(LoginAttempt.objects.exists())

    def test_logging_in_clears_earlier_mistakes(self):
        self.log_in(password='nope')
        self.log_in()
        self.assertFalse(LoginAttempt.objects.exists())

    def test_deactivated_accounts_cannot_log_in(self):
        User.objects.update(is_active=False)
        self.assertEqual(self.log_in().status_code, 400)


class CrossSiteTests(AccountTestCase):
    def test_changes_need_the_token_from_our_site(self):
        client = Client(enforce_csrf_checks=True)
        details = {'name': 'Ada', 'email': 'ada@example.com', 'password': PASSWORD}
        for name in ('sign-up', 'log-in', 'log-out'):
            with self.subTest(name=name):
                self.assertEqual(self.post(name, details, client).status_code, 403)

        token = client.get(reverse('account')).cookies['csrftoken'].value
        headers = {'X-CSRFToken': token}
        self.assertEqual(
            self.post('sign-up', details, client, **headers, Origin='https://evil.example').status_code, 403
        )
        self.assertEqual(self.post('sign-up', details, client, **headers).status_code, 201)

    def test_responses_are_never_cached(self):
        self.assertIn('no-store', self.client.get(reverse('account'))['Cache-Control'])
