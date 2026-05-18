"""
URL configuration for bookings app
"""
from django.urls import path
from . import views

urlpatterns = [
    # Home and Authentication
    path('', views.home, name='home'),
    path('register/', views.register_choice, name='register_choice'),
    path('register/student/', views.student_register, name='student_register'),
    path('register/tutor/', views.tutor_register, name='tutor_register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    
    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    path('notifications/', views.notifications, name='notifications'),
    
    # Profile
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('profile/tutor/complete/', views.complete_tutor_profile, name='complete_tutor_profile'),
    path('profile/tutor/edit/', views.edit_tutor_profile, name='edit_tutor_profile'),
    path('tutor/<int:tutor_id>/', views.tutor_profile, name='tutor_profile'),
    
    # Tutor
    path('tutor/dashboard/', views.tutor_dashboard, name='tutor_dashboard'),
    path('tutor/availability/', views.manage_availability, name='manage_availability'),
    path('tutor/bookings/', views.manage_bookings, name='manage_bookings'),
    
    # Student
    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    path('tutors/', views.tutor_listing, name='tutor_listing'),
    path('book/<int:tutor_id>/', views.book_tutor, name='book_tutor'),
    path('bookings/history/', views.booking_history, name='booking_history'),
    path('booking/<int:booking_id>/cancel/', views.cancel_booking, name='cancel_booking'),
    path('booking/<int:booking_id>/review/', views.leave_review, name='leave_review'),
    
    # Booking Management
    path('booking/<int:booking_id>/', views.booking_detail, name='booking_detail'),
    
    # Admin
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/tutor/<int:tutor_id>/approve/', views.approve_tutor, name='approve_tutor'),
]
