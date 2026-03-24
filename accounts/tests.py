from django.test import TestCase
from django.urls import reverse
from accounts.models import CustomUser


# Create your tests here.
class UserRegistrationTest(TestCase):

    def test_register_page_loads(self):
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200)

    def test_user_can_register(self):
        response = self.client.post(reverse('register'), {
            'username': 'testuser',
            'email': 'test@example.com',
            'password1': 'TestPass123!',  # NOSONAR
            'password2': 'TestPass123!',  # NOSONAR
        })
        self.assertEqual(CustomUser.objects.count(), 1)
        self.assertEqual(response.status_code, 302)

    def test_login_page_loads(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)

    def test_user_can_login(self):
        CustomUser.objects.create_user(
            username='testuser',
            password='TestPass123!'  # NOSONAR
        )
        response = self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'TestPass123!',  # NOSONAR
        })
        self.assertRedirects(response, reverse('event_list'))
        