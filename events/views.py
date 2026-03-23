from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from .models import Event
from .forms import EventForm
from bookings.models import Booking

# View to display the home page with upcoming events
def home(request):
    # Show only the next 6 upcoming events on the home page
    upcoming_events = Event.objects.filter(status='upcoming').order_by('date')[:6]
    return render(request, 'events/home.html', {'events': upcoming_events})


# View to list all events with optional filtering by status
def event_list(request):
    # Allow filtering events by status using a query parameter
    events = Event.objects.all()
    status_filter = request.GET.get('status', '')
    # If a status filter is applied, filter the events accordingly
    if status_filter:
        events = events.filter(status=status_filter)
    # Pass the current filter and available status choices to the template for rendering the filter UI    
    return render(request, 'events/event_list.html', {
        'events': events,
        'status_filter': status_filter,
        'status_choices': Event.STATUS_CHOICES,
    })


# View to display details of a specific event, including user's booking status if logged in
def event_detail(request, pk):
    event = get_object_or_404(Event, pk=pk)
    user_booking = None
    # If the user is authenticated, check if they have a confirmed booking for this event
    if request.user.is_authenticated:
        user_booking = Booking.objects.filter(event=event, user=request.user, status='confirmed').first()
    return render(request, 'events/event_detail.html', {
        'event': event,
        'user_booking': user_booking,
    })


@login_required
def create_event(request):
    # Only allow admin users to create events
    if not request.user.is_admin_user():
        messages.error(request, 'Only admins can create events.')
        return redirect('event_list')
    # Handle form submission for creating a new event
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES)
        if form.is_valid():
            event = form.save(commit=False)
            event.created_by = request.user
            event.save()
            messages.success(request, f'Event "{event.title}" created successfully!')
            return redirect('event_detail', pk=event.pk)
    # If the request method is GET, display an empty form for creating a new event
    else:
        form = EventForm()
    return render(request, 'events/event_form.html', {'form': form, 'action': 'Create'})


@login_required
def edit_event(request, pk):
    # Only allow admin users to edit events
    event = get_object_or_404(Event, pk=pk)
    if not request.user.is_admin_user():
        messages.error(request, 'Only admins can edit events.')
        return redirect('event_detail', pk=pk)
    # Store the old status to check for changes after form submission
    old_status = event.status
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES, instance=event)
        if form.is_valid():
            event = form.save()
            # Notify booked users if event was cancelled or changed
            if old_status != event.status or form.has_changed():
                _notify_booked_users_of_changes(event, old_status)
            messages.success(request, f'Event "{event.title}" updated successfully!')
            return redirect('event_detail', pk=event.pk)
    else:
        form = EventForm(instance=event)
    return render(request, 'events/event_form.html', {'form': form, 'action': 'Edit', 'event': event})


@login_required
def delete_event(request, pk):
    # Only allow admin users to delete events
    event = get_object_or_404(Event, pk=pk)
    if not request.user.is_admin_user():
        messages.error(request, 'Only admins can delete events.')
        return redirect('event_detail', pk=pk)
    # Confirm deletion with a POST request to prevent accidental deletions via GET requests
    if request.method == 'POST':
        # Notify booked users before deleting the event to allow them to make alternative arrangements
        _notify_booked_users_of_cancellation(event)
        title = event.title
        event.delete()
        messages.success(request, f'Event "{title}" has been deleted.')
        return redirect('event_list')
    return render(request, 'events/confirm_delete_event.html', {'event': event})


def _notify_booked_users_of_changes(event, old_status):
    # Send email to all confirmed attendees when event details change
    bookings = Booking.objects.filter(event=event, status='confirmed').select_related('user')
    for booking in bookings:
        # Send update email to each user with details about the changes to the event
        subject = f'Update: {event.title}'
        message = render_to_string('emails/event_changed.html', {
            'user': booking.user,
            'event': event,
            'old_status': old_status,
        })
        send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [booking.user.email], fail_silently=True)


def _notify_booked_users_of_cancellation(event):
    # Send email to all confirmed attendees when event is deleted
    bookings = Booking.objects.filter(event=event, status='confirmed').select_related('user')
    for booking in bookings:
        # Send cancellation email to each user with details about the cancelled event
        subject = f'Event Cancelled: {event.title}'
        message = render_to_string('emails/event_cancelled.html', {
            'user': booking.user,
            'event': event,
        })
        send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [booking.user.email], fail_silently=True)
