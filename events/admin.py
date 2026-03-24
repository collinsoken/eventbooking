from django.contrib import admin
from .models import Event


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ['title', 'date', 'venue', 'capacity', 'available_seats', 'status']
    list_filter = ['status', 'date']
    search_fields = ['title', 'venue']
