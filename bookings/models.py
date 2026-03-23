import uuid
from django.db import models
from django.conf import settings
from events.models import Event


class Booking(models.Model):
    # Define booking status choices
    STATUS_CHOICES = (
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
    )

    # Generate a unique booking ID using UUID
    booking_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    
    # Link the booking to a user and an event, with appropriate relationships
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                              related_name='bookings')
    
    # Link the booking to an event, allowing access to related bookings from the event model
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='bookings')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='confirmed')
    booked_at = models.DateTimeField(auto_now_add=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-booked_at']

    def __str__(self):
        return f"Booking {self.booking_id} - {self.user.username} for {self.event.title}"

    @property
    # Generate a short version of the booking ID for display purposes
    def short_id(self):
        return str(self.booking_id).upper()[:8]
