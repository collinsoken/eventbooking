from django.contrib import admin
from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['short_id', 'user', 'event', 'status', 'booked_at']
    list_filter = ['status']
    search_fields = ['user__username', 'event__title', 'booking_id']
    readonly_fields = ['booking_id', 'booked_at']
