from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils import timezone
from django.db import transaction

from events.models import Event
from .models import Booking


@login_required
# This view handles the booking process for an event.
def book_event(request, event_pk):
    event = get_object_or_404(Event, pk=event_pk)

    # Check if event is available for booking
    if not event.is_available:
        messages.error(request, 'This event is not available for booking.')
        return redirect('event_detail', pk=event_pk)

    # Check if user already has a booking
    existing = Booking.objects.filter(user=request.user, event=event, status='confirmed').first()
    if existing:
        messages.warning(request, 'You have already booked this event.')
        return redirect('event_detail', pk=event_pk)

    # Clean up any cancelled bookings so a fresh one can be created
    Booking.objects.filter(user=request.user, event=event, status='cancelled').delete()

    # Check if event has capacity before allowing booking
    if request.method == 'POST':
        with transaction.atomic():  # Start a transaction to ensure atomicity of the booking process
            # Re-check capacity inside a transaction to prevent overbooking in concurrent scenarios
            confirmed_count = event.bookings.filter(status='confirmed').select_for_update().count()
            if confirmed_count >= event.capacity:
                messages.error(request, 'Sorry, this event is now fully booked.')
                return redirect('event_detail', pk=event_pk)

            booking = Booking.objects.create(user=request.user, event=event, status='confirmed')

        # Send confirmation email
        _send_booking_confirmation(booking)
        messages.success(request, f'Booking confirmed! Your booking ID is {booking.short_id}.')
        return redirect('booking_detail', booking_id=booking.booking_id)

    return render(request, 'bookings/confirm_booking.html', {'event': event})


@login_required
# This view allows users to cancel their existing bookings.
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, booking_id=booking_id, user=request.user)

    if booking.status == 'cancelled':
        messages.warning(request, 'This booking is already cancelled.')
        return redirect('my_bookings')

    if request.method == 'POST':
        booking.status = 'cancelled'
        booking.cancelled_at = timezone.now()
        booking.save()
        # Send cancellation email
        _send_cancellation_email(booking)
        messages.success(request, 'Your booking has been cancelled.')
        return redirect('my_bookings')

    return render(request, 'bookings/confirm_cancel.html', {'booking': booking})


@login_required
# This view displays the user's bookings, allowing them to see their upcoming and past events.
def my_bookings(request):
    # Show the user's bookings, with related event data for display
    bookings = Booking.objects.filter(user=request.user).select_related('event')
    return render(request, 'bookings/my_bookings.html', {'bookings': bookings})


@login_required
def booking_detail(request, booking_id):
    # Show details of a specific booking
    booking = get_object_or_404(Booking, booking_id=booking_id, user=request.user)
    return render(request, 'bookings/booking_detail.html', {'booking': booking})


@login_required
def all_bookings(request):
    # Only allow admin users to access the list of all bookings
    if not request.user.is_admin_user():
        messages.error(request, 'Access denied.')
        return redirect('event_list')
    bookings = Booking.objects.all().select_related('event', 'user').order_by('-booked_at')
    return render(request, 'bookings/all_bookings.html', {'bookings': bookings})


def _send_booking_confirmation(booking):
    # Send a booking confirmation email to the user
    subject = f'Booking Confirmed: {booking.event.title}'
    # Render the email template with booking details
    message = render_to_string('emails/booking_confirmation.html', {'booking': booking})
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [booking.user.email], fail_silently=True)


def _send_cancellation_email(booking):
    # Send a booking cancellation email to the user
    subject = f'Booking Cancelled: {booking.event.title}'
    message = render_to_string('emails/booking_cancellation.html', {'booking': booking})
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [booking.user.email], fail_silently=True)
