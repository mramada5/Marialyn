"""
Django views for the Online Tutoring Booking Management System
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.db.models import Q
from datetime import datetime, timedelta
from django.utils import timezone

from .models import Tutor, Booking, Review, Notification, Availability
from .forms import (
    StudentRegistrationForm, TutorRegistrationForm, TutorProfileForm,
    BookingForm, BookingManagementForm, ReviewForm, UserProfileForm,
    SearchTutorForm, AvailabilityForm
)


# ==================== Authentication Views ====================

def home(request):
    """Home page view"""
    context = {
        'total_tutors': Tutor.objects.filter(is_approved=True).count(),
        'total_bookings': Booking.objects.filter(status='completed').count(),
    }
    return render(request, 'bookings/home.html', context)


def register_choice(request):
    """Choose registration type (student/tutor)"""
    return render(request, 'bookings/register_choice.html')


def student_register(request):
    """Student registration view"""
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Account created successfully! You can now log in.')
            return redirect('login')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = StudentRegistrationForm()

    return render(request, 'bookings/student_register.html', {'form': form})


def tutor_register(request):
    """Tutor registration view"""
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = TutorRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Create tutor profile (requires completion)
            messages.success(request, 'Account created! Please complete your profile. Admin will review and approve your account.')
            login(request, user)
            return redirect('complete_tutor_profile')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = TutorRegistrationForm()

    return render(request, 'bookings/tutor_register.html', {'form': form})


def user_login(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'bookings/login.html')


@login_required
def user_logout(request):
    """User logout view"""
    logout(request)
    messages.success(request, 'Logged out successfully.')
    return redirect('home')


# ==================== Profile Views ====================

@login_required
def complete_tutor_profile(request):
    """Tutor profile completion view"""
    try:
        tutor = request.user.tutor_profile
    except Tutor.DoesNotExist:
        tutor = None

    if request.method == 'POST':
        form = TutorProfileForm(request.POST, request.FILES, instance=tutor)
        if form.is_valid():
            tutor = form.save(commit=False)
            tutor.user = request.user
            tutor.save()
            messages.success(request, 'Profile created successfully! Waiting for admin approval.')
            return redirect('tutor_dashboard')
    else:
        form = TutorProfileForm(instance=tutor)

    return render(request, 'bookings/complete_tutor_profile.html', {'form': form})


@login_required
def tutor_profile(request, tutor_id):
    """View tutor profile (public view)"""
    tutor = get_object_or_404(Tutor, id=tutor_id, is_approved=True)
    reviews = tutor.reviews.all()
    availability = tutor.availability.filter(is_available=True)

    context = {
        'tutor': tutor,
        'reviews': reviews,
        'availability': availability,
        'average_rating': tutor.get_average_rating(),
        'review_count': tutor.get_review_count(),
    }
    return render(request, 'bookings/tutor_profile.html', context)


@login_required
def edit_profile(request):
    """Edit user profile view"""
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('dashboard')
    else:
        form = UserProfileForm(instance=request.user)

    return render(request, 'bookings/edit_profile.html', {'form': form})


# ==================== Tutor Views ====================

@login_required
def tutor_dashboard(request):
    """Tutor dashboard view"""
    try:
        tutor = request.user.tutor_profile
    except Tutor.DoesNotExist:
        messages.error(request, 'Please complete your tutor profile first.')
        return redirect('complete_tutor_profile')

    pending_bookings = tutor.tutor_bookings.filter(status='pending')
    accepted_bookings = tutor.tutor_bookings.filter(status='accepted')
    completed_bookings = tutor.tutor_bookings.filter(status='completed')

    context = {
        'tutor': tutor,
        'pending_count': pending_bookings.count(),
        'accepted_count': accepted_bookings.count(),
        'completed_count': completed_bookings.count(),
        'pending_bookings': pending_bookings[:5],
        'accepted_bookings': accepted_bookings,
    }
    return render(request, 'bookings/tutor_dashboard.html', context)


@login_required
def edit_tutor_profile(request):
    """Edit tutor profile view"""
    tutor = get_object_or_404(Tutor, user=request.user)

    if request.method == 'POST':
        form = TutorProfileForm(request.POST, request.FILES, instance=tutor)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('tutor_dashboard')
    else:
        form = TutorProfileForm(instance=tutor)

    return render(request, 'bookings/edit_tutor_profile.html', {'form': form})


@login_required
def manage_availability(request):
    """Manage tutor availability view"""
    tutor = get_object_or_404(Tutor, user=request.user)
    availability_slots = tutor.availability.all()

    if request.method == 'POST':
        form = AvailabilityForm(request.POST)
        if form.is_valid():
            availability = form.save(commit=False)
            availability.tutor = tutor
            availability.save()
            messages.success(request, 'Availability slot added successfully.')
            return redirect('manage_availability')
    else:
        form = AvailabilityForm()

    context = {
        'form': form,
        'availability_slots': availability_slots,
    }
    return render(request, 'bookings/manage_availability.html', context)


@login_required
def manage_bookings(request):
    """Manage booking requests (tutor view)"""
    tutor = get_object_or_404(Tutor, user=request.user)
    bookings = tutor.tutor_bookings.filter(status='pending')

    context = {'bookings': bookings}
    return render(request, 'bookings/manage_bookings.html', context)


@login_required
def booking_detail(request, booking_id):
    """View booking details and manage status"""
    booking = get_object_or_404(Booking, id=booking_id)

    # Check if user is the tutor or student
    if request.user != booking.tutor.user and request.user != booking.student:
        if not request.user.is_staff:
            messages.error(request, 'You do not have permission to view this booking.')
            return redirect('dashboard')

    review_form = None
    form = BookingManagementForm(instance=booking)

    if request.method == 'POST':
        if request.user == booking.tutor.user:
            form = BookingManagementForm(request.POST, instance=booking)
            if form.is_valid():
                old_status = booking.status
                booking = form.save()

                # Create notification
                if booking.status == 'accepted':
                    Notification.objects.create(
                        user=booking.student,
                        notification_type='booking_accepted',
                        title='Booking Accepted',
                        message=f'{booking.tutor.user.get_full_name()} has accepted your booking request.',
                        related_booking=booking
                    )
                    messages.success(request, 'Booking accepted.')
                elif booking.status == 'rejected':
                    Notification.objects.create(
                        user=booking.student,
                        notification_type='booking_rejected',
                        title='Booking Rejected',
                        message=f'Your booking request has been rejected.',
                        related_booking=booking
                    )
                    messages.success(request, 'Booking rejected.')

                return redirect('manage_bookings')
        elif request.user == booking.student and booking.status == 'completed' and not booking.has_review:
            review_form = ReviewForm(request.POST)
            if review_form.is_valid():
                review = review_form.save(commit=False)
                review.booking = booking
                review.student = request.user
                review.tutor = booking.tutor
                review.save()

                Notification.objects.create(
                    user=booking.tutor.user,
                    notification_type='new_review',
                    title='New Review',
                    message=f'{request.user.get_full_name()} has left a {review.rating}-star review.',
                    related_booking=booking
                )

                messages.success(request, 'Thank you! Your review has been submitted.')
                return redirect('booking_detail', booking_id=booking.id)
            else:
                # keep the review form with validation errors
                pass
    else:
        if request.user == booking.student and booking.status == 'completed' and not booking.has_review:
            review_form = ReviewForm()

    has_review = hasattr(booking, 'review')
    context = {
        'booking': booking,
        'form': form,
        'is_tutor': request.user == booking.tutor.user,
        'review_form': review_form,
        'has_review': has_review,
        'review': booking.review if has_review else None,
    }
    return render(request, 'bookings/booking_detail.html', context)


# ==================== Student Views ====================

@login_required
def student_dashboard(request):
    """Student dashboard view"""
    upcoming_bookings = request.user.student_bookings.filter(
        booking_date__gte=timezone.now().date(),
        status__in=['pending', 'accepted']
    )
    completed_bookings = request.user.student_bookings.filter(status='completed')
    pending_reviews = completed_bookings.filter(review__isnull=True)

    context = {
        'upcoming_count': upcoming_bookings.count(),
        'completed_count': completed_bookings.count(),
        'pending_reviews_count': pending_reviews.count(),
        'upcoming_bookings': upcoming_bookings[:5],
        'completed_bookings': completed_bookings[:5],
    }
    return render(request, 'bookings/student_dashboard.html', context)


@login_required
def tutor_listing(request):
    """List all approved tutors with search/filter"""
    tutors = Tutor.objects.filter(is_approved=True)

    if request.method == 'POST':
        form = SearchTutorForm(request.POST)
        if form.is_valid():
            subject = form.cleaned_data.get('subject')
            search = form.cleaned_data.get('search')

            if subject:
                tutors = tutors.filter(
                    Q(subject=subject) | Q(subjects__contains=[subject])
                )
            if search:
                tutors = tutors.filter(
                    Q(user__first_name__icontains=search) |
                    Q(user__last_name__icontains=search) |
                    Q(user__username__icontains=search)
                )
    else:
        form = SearchTutorForm()

    context = {
        'tutors': tutors,
        'form': form,
    }
    return render(request, 'bookings/tutor_listing.html', context)


@login_required
def book_tutor(request, tutor_id):
    """Book a tutoring session"""
    tutor = get_object_or_404(Tutor, id=tutor_id, is_approved=True)

    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            # Check for double booking
            booking_date = form.cleaned_data.get('booking_date')
            start_time = form.cleaned_data.get('start_time')
            duration_minutes = form.cleaned_data.get('duration_minutes')

            # Calculate end time
            from datetime import datetime, timedelta
            start_dt = datetime.combine(booking_date, start_time)
            end_dt = start_dt + timedelta(minutes=duration_minutes)
            end_time = end_dt.time()

            # Check for conflicts
            conflicting_booking = Booking.objects.filter(
                tutor=tutor,
                booking_date=booking_date,
                status__in=['pending', 'accepted', 'completed']
            ).exclude(status='rejected').exclude(status='cancelled')

            has_conflict = False
            for existing_booking in conflicting_booking:
                existing_end_dt = datetime.combine(
                    existing_booking.booking_date,
                    existing_booking.start_time
                ) + timedelta(minutes=existing_booking.duration_minutes)

                if not (end_time <= existing_booking.start_time or 
                        start_time >= existing_end_dt.time()):
                    has_conflict = True
                    break

            if has_conflict:
                messages.error(request, 'This time slot is already booked. Please choose another time.')
                return redirect('book_tutor', tutor_id=tutor_id)

            booking = form.save(commit=False)
            booking.student = request.user
            booking.tutor = tutor
            booking.save()

            # Create notification for tutor
            Notification.objects.create(
                user=tutor.user,
                notification_type='booking_request',
                title='New Booking Request',
                message=f'{request.user.get_full_name()} has requested a booking for {booking_date}.',
                related_booking=booking
            )

            messages.success(request, 'Booking request sent successfully!')
            return redirect('student_dashboard')
    else:
        form = BookingForm()

    context = {
        'tutor': tutor,
        'form': form,
    }
    return render(request, 'bookings/book_tutor.html', context)


@login_required
def booking_history(request):
    """View student booking history"""
    bookings = request.user.student_bookings.all()

    # Filter by status if provided
    status_filter = request.GET.get('status', '')
    if status_filter:
        bookings = bookings.filter(status=status_filter)

    context = {
        'bookings': bookings,
        'status_filter': status_filter,
    }
    return render(request, 'bookings/booking_history.html', context)


@login_required
def cancel_booking(request, booking_id):
    """Cancel a booking (student)"""
    booking = get_object_or_404(Booking, id=booking_id, student=request.user)

    if booking.status not in ['pending', 'accepted']:
        messages.error(request, 'This booking cannot be cancelled.')
        return redirect('booking_history')

    booking.status = 'cancelled'
    booking.save()

    # Notify tutor
    Notification.objects.create(
        user=booking.tutor.user,
        notification_type='booking_cancelled',
        title='Booking Cancelled',
        message=f'{request.user.get_full_name()} has cancelled their booking.',
        related_booking=booking
    )

    messages.success(request, 'Booking cancelled successfully.')
    return redirect('booking_history')


@login_required
def leave_review(request, booking_id):
    """Leave a review for a completed booking"""
    booking = get_object_or_404(Booking, id=booking_id, student=request.user, status='completed')

    # Check if review already exists
    if hasattr(booking, 'review'):
        messages.warning(request, 'You have already reviewed this booking.')
        return redirect('booking_history')

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.booking = booking
            review.student = request.user
            review.tutor = booking.tutor
            review.save()

            # Create notification for tutor
            Notification.objects.create(
                user=booking.tutor.user,
                notification_type='new_review',
                title='New Review',
                message=f'{request.user.get_full_name()} has left a {review.rating}-star review.',
                related_booking=booking
            )

            messages.success(request, 'Review submitted successfully.')
            return redirect('booking_history')
    else:
        form = ReviewForm()

    context = {
        'booking': booking,
        'form': form,
    }
    return render(request, 'bookings/leave_review.html', context)


# ==================== Admin Views ====================

@login_required
def admin_dashboard(request):
    """Admin dashboard view"""
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('home')

    context = {
        'total_users': User.objects.count(),
        'total_tutors': Tutor.objects.count(),
        'pending_tutors': Tutor.objects.filter(is_approved=False).count(),
        'total_bookings': Booking.objects.count(),
        'pending_tutors_list': Tutor.objects.filter(is_approved=False)[:5],
        'recent_bookings': Booking.objects.all()[:5],
    }
    return render(request, 'bookings/admin_dashboard.html', context)


@login_required
def approve_tutor(request, tutor_id):
    """Approve a tutor account"""
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission.')
        return redirect('home')

    tutor = get_object_or_404(Tutor, id=tutor_id)
    tutor.is_approved = True
    tutor.save()

    # Create notification
    Notification.objects.create(
        user=tutor.user,
        notification_type='tutor_approved',
        title='Account Approved',
        message='Your tutor account has been approved by the admin.',
    )

    messages.success(request, f'{tutor.user.username} has been approved.')
    return redirect('admin_dashboard')


@login_required
def dashboard(request):
    """Unified dashboard that redirects to appropriate dashboard based on user role"""
    if request.user.is_staff:
        return redirect('admin_dashboard')
    
    try:
        tutor = request.user.tutor_profile
        return redirect('tutor_dashboard')
    except Tutor.DoesNotExist:
        return redirect('student_dashboard')


@login_required
def notifications(request):
    """View user notifications"""
    user_notifications = request.user.notifications.all()
    unread_count = user_notifications.filter(is_read=False).count()

    # Mark as read if viewing
    if request.method == 'POST':
        notification_id = request.POST.get('notification_id')
        notification = get_object_or_404(Notification, id=notification_id, user=request.user)
        notification.is_read = True
        notification.save()

    context = {
        'notifications': user_notifications,
        'unread_count': unread_count,
    }
    return render(request, 'bookings/notifications.html', context)
