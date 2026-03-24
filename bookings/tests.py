from django.test import TestCase
from django.urls import reverse
from accounts.models import CustomUser
from events.models import Event
from bookings.models import Booking
from django.utils import timezone
from datetime import timedelta


# Create your tests here.
class BookingTests(TestCase):

    def setUp(self):
        self.admin = CustomUser.objects.create_user(
            username='admin',
            password='AdminPass123!',  # NOSONAR
            role='admin'
        )
        self.user = CustomUser.objects.create_user(
            username='attendee',
            password='AttendeePass123!',  # NOSONAR
            role='attendee'
        )
        self.event = Event.objects.create(
            title='Test Event',
            description='Test Description',
            venue='Test Venue',
            date=timezone.now() + timedelta(days=7),
            capacity=10,
            status='upcoming',
            created_by=self.admin
        )

    def test_unauthenticated_user_cannot_book(self):
        response = self.client.get(
            reverse('book_event', args=[self.event.pk])
        )
        self.assertEqual(response.status_code, 302)

    def test_user_can_book_event(self):
        self.client.login(username='attendee', password='AttendeePass123!')  # NOSONAR
        self.client.post(reverse('book_event', args=[self.event.pk]))
        self.assertEqual(
            Booking.objects.filter(
                user=self.user,
                event=self.event,
                status='confirmed'
            ).count(), 1
        )

    def test_overbooking_prevented(self):
        self.event.capacity = 1
        self.event.save()
        # First booking
        Booking.objects.create(
            user=self.admin,
            event=self.event,
            status='confirmed'
        )
        # Second booking attempt
        self.client.login(username='attendee', password='AttendeePass123!')  # NOSONAR
        self.client.post(reverse('book_event', args=[self.event.pk]))
        self.assertEqual(
            Booking.objects.filter(status='confirmed').count(), 1
        )

    def test_user_can_cancel_booking(self):
        self.client.login(username='attendee', password='AttendeePass123!')  # NOSONAR
        booking = Booking.objects.create(
            user=self.user,
            event=self.event,
            status='confirmed'
        )
        self.client.post(reverse('cancel_booking', args=[booking.booking_id]))
        booking.refresh_from_db()
        self.assertEqual(booking.status, 'cancelled')

    def test_my_bookings_page_loads(self):
        self.client.login(username='attendee', password='AttendeePass123!')  # NOSONAR
        response = self.client.get(reverse('my_bookings'))
        self.assertEqual(response.status_code, 200)

    def test_unique_booking_id_generated(self):
        booking = Booking.objects.create(
            user=self.user,
            event=self.event,
            status='confirmed'
        )
        self.assertIsNotNone(booking.booking_id)
