from django.urls import path
from . import views

urlpatterns = [
    # Home and authentication
    path('', views.home, name='home'),
    
    # User authentication
    path('register/', views.user_register, name='user_register'),
    path('login/', views.user_login, name='user_login'),
    path('logout/', views.user_logout, name='user_logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Admin authentication
    path('admin-login/', views.admin_login, name='admin_login'),
    path('admin-register/', views.admin_register, name='admin_register'),
    path('admin-logout/', views.admin_logout, name='admin_logout'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    
    # Temple management (Admin)
    path('temple/add/', views.add_temple, name='add_temple'),
    path('temple/<uuid:temple_id>/edit/', views.edit_temple, name='edit_temple'),
    path('temple/<uuid:temple_id>/delete/', views.delete_temple, name='delete_temple'),
    path('temple/<uuid:temple_id>/timeslot/add/', views.add_timeslot, name='add_timeslot'),
    
    # Booking views
    path('temple/<uuid:temple_id>/book/', views.book_temple, name='book_temple'),
    path('booking/<uuid:booking_id>/cancel/', views.cancel_booking, name='cancel_booking'),
    path('booking/<uuid:booking_id>/details/', views.view_booking_details, name='view_booking_details'),
]