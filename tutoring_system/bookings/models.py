"""
Database models for the Online Tutoring Booking Management System
"""
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from datetime import timedelta

class Tutor(models.Model):
    """
    Model to store tutor information
    """
    SUBJECT_CHOICES = [
        ('mathematics', 'Mathematics'),
        ('science', 'Science'),
        ('filipino', 'Filipino'),
        ('english', 'English'),
        ('history', 'History'),
        ('geography', 'Geography'),
        ('chemistry', 'Chemistry'),
        ('physics', 'Physics'),
        ('biology', 'Biology'),
        ('economics', 'Economics'),
        ('programming', 'Programming'),
        ('spanish', 'Spanish'),
        ('french', 'French'),
        ('other', 'Other'),
    ]

    EXPERIENCE_LEVEL_CHOICES = [
        ('beginner', 'Beginner (0-2 years)'),
        ('intermediate', 'Intermediate (2-5 years)'),
        ('advanced', 'Advanced (5+ years)'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='tutor_profile')
    subject = models.CharField(max_length=50, choices=SUBJECT_CHOICES)
    subjects = models.JSONField(default=list, blank=True)
    bio = models.TextField(max_length=500, blank=True)
    hourly_rate = models.DecimalField(max_digits=6, decimal_places=2, validators=[MinValueValidator(5)])
    experience_level = models.CharField(max_length=20, choices=EXPERIENCE_LEVEL_CHOICES, default='beginner')
    is_approved = models.BooleanField(default=False)  # Admin approval required
    profile_picture = models.ImageField(upload_to='tutor_profiles/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        all_subjects = ", ".join(self.subjects) if self.subjects else self.subject
        return f"{self.user.get_full_name() or self.user.username} - {all_subjects}"

    def get_all_subjects_display(self):
        if self.subjects:
            return ", ".join(self.subjects)
        return self.get_subject_display()

    def get_average_rating(self):
        """Calculate average rating from reviews"""
        reviews = self.reviews.all()
        if reviews:
            total_rating = sum(review.rating for review in reviews)
            return round(total_rating / len(reviews), 1)
        return 0

    def get_review_count(self):
        """Get total number of reviews"""
        return self.reviews.count()


class Availability(models.Model):
    """
    Model to store tutor's available time slots
    """
    DAY_CHOICES = [
        ('monday', 'Monday'),
        ('tuesday', 'Tuesday'),
        ('wednesday', 'Wednesday'),
        ('thursday', 'Thursday'),
        ('friday', 'Friday'),
        ('saturday', 'Saturday'),
        ('sunday', 'Sunday'),
    ]

    tutor = models.ForeignKey(Tutor, on_delete=models.CASCADE, related_name='availability')
    day_of_week = models.CharField(max_length=20, choices=DAY_CHOICES)
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_available = models.BooleanField(default=True)

    class Meta:
        unique_together = ['tutor', 'day_of_week', 'start_time', 'end_time']
        verbose_name_plural = "Availabilities"

    def __str__(self):
        return f"{self.tutor.user.username} - {self.day_of_week}: {self.start_time} to {self.end_time}"


class Booking(models.Model):
    """
    Model to store booking information
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    DURATION_CHOICES = [
        (30, '30 minutes'),
        (60, '1 hour'),
        (90, '1.5 hours'),
        (120, '2 hours'),
    ]

    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='student_bookings')
    tutor = models.ForeignKey(Tutor, on_delete=models.CASCADE, related_name='tutor_bookings')
    booking_date = models.DateField()
    start_time = models.TimeField()
    duration_minutes = models.IntegerField(choices=DURATION_CHOICES, default=60)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    notes = models.TextField(blank=True, max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    rejection_reason = models.TextField(blank=True, max_length=500)

    class Meta:
        ordering = ['-booking_date', '-start_time']

    def __str__(self):
        return f"{self.student.username} - {self.tutor.user.username} - {self.booking_date} {self.start_time}"

    def get_end_time(self):
        """Calculate end time based on duration"""
        from datetime import datetime, timedelta
        start = datetime.combine(self.booking_date, self.start_time)
        end = start + timedelta(minutes=self.duration_minutes)
        return end.time()

    def is_past(self):
        """Check if booking is in the past"""
        from datetime import datetime
        booking_datetime = datetime.combine(self.booking_date, self.start_time)
        return booking_datetime < timezone.now()

    def can_be_edited(self):
        """Check if booking can still be edited"""
        return self.status == 'pending' and not self.is_past()

    @property
    def has_review(self):
        """Return whether the booking already has a review."""
        return getattr(self, 'review', None) is not None


class Review(models.Model):
    """
    Model to store reviews and ratings from students to tutors
    """
    RATING_CHOICES = [
        (1, '1 - Poor'),
        (2, '2 - Fair'),
        (3, '3 - Good'),
        (4, '4 - Very Good'),
        (5, '5 - Excellent'),
    ]

    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='review')
    tutor = models.ForeignKey(Tutor, on_delete=models.CASCADE, related_name='reviews')
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews_given')
    rating = models.IntegerField(choices=RATING_CHOICES)
    comment = models.TextField(blank=True, max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.username} rated {self.tutor.user.username} - {self.rating} stars"

    class Meta:
        unique_together = ['booking', 'tutor', 'student']


class Notification(models.Model):
    """
    Model to store notifications for users
    """
    NOTIFICATION_TYPES = [
        ('booking_request', 'Booking Request'),
        ('booking_accepted', 'Booking Accepted'),
        ('booking_rejected', 'Booking Rejected'),
        ('booking_cancelled', 'Booking Cancelled'),
        ('tutor_approved', 'Tutor Approved'),
        ('new_review', 'New Review'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=50, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    related_booking = models.ForeignKey(Booking, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.title}"
