from django.urls import path
from . import views

urlpatterns = [
    path('my/', views.my_bookings, name='my_bookings'),
    path('all/', views.all_bookings, name='all_bookings'),
    path('book/<int:event_pk>/', views.book_event, name='book_event'),
    path('<uuid:booking_id>/', views.booking_detail, name='booking_detail'),
    path('<uuid:booking_id>/cancel/', views.cancel_booking, name='cancel_booking'),
]
