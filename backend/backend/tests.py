from django.test import TestCase


class HomeTests(TestCase):
    def test_lists_endpoints_that_work(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        for name, url in response.json()['endpoints'].items():
            with self.subTest(name=name):
                self.assertEqual(self.client.get(url).status_code, 200)
