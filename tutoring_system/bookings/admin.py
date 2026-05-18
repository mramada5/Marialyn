"""
Admin configuration for bookings app
"""
from django.contrib import admin
from .models import Tutor, Booking, Review, Notification, Availability

admin.site.site_header = 'Tutoring System Admin'
admin.site.site_title = 'Tutoring Admin'
admin.site.index_title = 'Admin Dashboard'

@admin.register(Tutor)
class TutorAdmin(admin.ModelAdmin):
    list_display = ('user', 'subject', 'get_subjects_display', 'hourly_rate', 'is_approved', 'created_at')
    list_filter = ('subject', 'is_approved', 'experience_level')
    search_fields = ('user__username', 'user__email', 'subject')

    def get_subjects_display(self, obj):
        return obj.get_all_subjects_display()
    get_subjects_display.short_description = 'Subjects'
    actions = ['approve_tutors']
    
    def approve_tutors(self, request, queryset):
        queryset.update(is_approved=True)
    approve_tutors.short_description = "Approve selected tutors"

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('student', 'tutor', 'booking_date', 'start_time', 'status', 'created_at')
    list_filter = ('status', 'booking_date', 'tutor__subject')
    search_fields = ('student__username', 'tutor__user__username')

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('student', 'tutor', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('student__username', 'tutor__user__username')

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'title', 'notification_type', 'is_read', 'created_at')
    list_filter = ('notification_type', 'is_read', 'created_at')
    search_fields = ('user__username', 'title')

@admin.register(Availability)
class AvailabilityAdmin(admin.ModelAdmin):
    list_display = ('tutor', 'day_of_week', 'start_time', 'end_time', 'is_available')
    list_filter = ('day_of_week', 'is_available')
    search_fields = ('tutor__user__username',)
