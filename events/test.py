from django.test import TestCase
from django.urls import reverse
from accounts.models import CustomUser
from events.models import Event
from django.utils import timezone
from datetime import timedelta


# Create your tests here.
class EventTests(TestCase):

    def setUp(self):
        # Create an admin user for tests that need one
        self.admin = CustomUser.objects.create_user(
            username='admin',
            password='AdminPass123!',  # NOSONAR
            role='admin'
        )
        # Create a regular attendee user
        self.user = CustomUser.objects.create_user(
            username='attendee',
            password='AttendeePass123!',  # NOSONAR
            role='attendee'
        )
        # Create a test event
        self.event = Event.objects.create(
            title='Test Event',
            description='Test Description',
            venue='Test Venue',
            date=timezone.now() + timedelta(days=7),
            capacity=10,
            status='upcoming',
            created_by=self.admin
        )

    def test_event_list_loads(self):
        response = self.client.get(reverse('event_list'))
        self.assertEqual(response.status_code, 200)

    def test_event_detail_loads(self):
        response = self.client.get(reverse('event_detail', args=[self.event.pk]))
        self.assertEqual(response.status_code, 200)

    def test_admin_can_create_event(self):
        self.client.login(username='admin', password='AdminPass123!')  # NOSONAR
        response = self.client.get(reverse('create_event'))
        self.assertEqual(response.status_code, 200)

    def test_attendee_cannot_access_create_event(self):
        self.client.login(username='attendee', password='AttendeePass123!')  # NOSONAR
        response = self.client.get(reverse('create_event'))
        self.assertEqual(response.status_code, 302)

    def test_available_seats_count(self):
        self.assertEqual(self.event.available_seats, 10)

    def test_event_is_available(self):
        self.assertTrue(self.event.is_available)
