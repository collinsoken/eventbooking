from django.db import models
from django.conf import settings
from django.utils import timezone


class Event(models.Model):
    STATUS_CHOICES = (
        ('upcoming', 'Upcoming'),
        ('ongoing', 'Ongoing'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    )

    title = models.CharField(max_length=200)
    description = models.TextField()
    venue = models.CharField(max_length=300)
    date = models.DateTimeField()
    capacity = models.PositiveIntegerField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='upcoming')
    image = models.ImageField(upload_to='events/', blank=True, null=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                   related_name='events_created')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['date']

    def __str__(self):
        return self.title

    @property
    # Calculate available seats based on confirmed bookings
    def available_seats(self):
        booked = self.bookings.filter(status='confirmed').count()
        return self.capacity - booked

    @property
    # Determine if the event is available for booking based on status, date, and available seats
    def is_available(self):
        return self.available_seats > 0 and self.status == 'upcoming' and self.date > timezone.now()

    @property
    # Calculate the number of confirmed bookings for the event
    def booked_count(self):
        return self.bookings.filter(status='confirmed').count()
