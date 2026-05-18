"""
Django forms for the Online Tutoring Booking Management System
"""
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Tutor, Booking, Review, Availability


class StudentRegistrationForm(UserCreationForm):
    """Form for student registration"""
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=100, required=True)
    last_name = forms.CharField(max_length=100, required=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].help_text = 'At least 8 characters long'
        self.fields['password2'].help_text = 'Must match password above'


class TutorRegistrationForm(UserCreationForm):
    """Form for tutor registration"""
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=100, required=True)
    last_name = forms.CharField(max_length=100, required=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].help_text = 'At least 8 characters long'


class TutorProfileForm(forms.ModelForm):
    """Form for tutors to create/update their profile"""
    subjects = forms.MultipleChoiceField(
        choices=Tutor.SUBJECT_CHOICES,
        required=False,
        widget=forms.SelectMultiple(attrs={'class': 'form-control', 'size': '6'}),
        help_text='Select all subjects you can teach.'
    )

    class Meta:
        model = Tutor
        fields = ('subject', 'subjects', 'bio', 'hourly_rate', 'experience_level', 'profile_picture')
        widgets = {
            'subject': forms.Select(attrs={'class': 'form-control'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Tell students about yourself...'}),
            'hourly_rate': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '5'}),
            'experience_level': forms.Select(attrs={'class': 'form-control'}),
            'profile_picture': forms.FileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.subjects:
            self.fields['subjects'].initial = self.instance.subjects

    def clean_subjects(self):
        subjects = self.cleaned_data.get('subjects', [])
        return subjects


class AvailabilityForm(forms.ModelForm):
    """Form for tutors to set their availability"""
    class Meta:
        model = Availability
        fields = ('day_of_week', 'start_time', 'end_time', 'is_available')
        widgets = {
            'day_of_week': forms.Select(attrs={'class': 'form-control'}),
            'start_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'is_available': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class BookingForm(forms.ModelForm):
    """Form for students to create a booking"""
    booking_date = forms.DateField(
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        help_text='Select a date in the future'
    )

    class Meta:
        model = Booking
        fields = ('booking_date', 'start_time', 'duration_minutes', 'notes')
        widgets = {
            'start_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'duration_minutes': forms.Select(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Any additional notes for the tutor...'}),
        }


class BookingManagementForm(forms.ModelForm):
    """Form for tutors to accept/reject bookings"""
    class Meta:
        model = Booking
        fields = ('status', 'rejection_reason')
        widgets = {
            'status': forms.Select(attrs={'class': 'form-control'}),
            'rejection_reason': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Reason for rejection (if applicable)...'}),
        }


class ReviewForm(forms.ModelForm):
    """Form for students to leave reviews"""
    class Meta:
        model = Review
        fields = ('rating', 'comment')
        widgets = {
            'rating': forms.RadioSelect(choices=Review.RATING_CHOICES),
            'comment': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Share your experience (optional)...'}),
        }


class UserProfileForm(forms.ModelForm):
    """Form for users to update their profile"""
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email')
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }


class SearchTutorForm(forms.Form):
    """Form for students to search for tutors"""
    SUBJECT_CHOICES = [('', 'All Subjects')] + list(Tutor.SUBJECT_CHOICES)
    
    subject = forms.ChoiceField(
        choices=SUBJECT_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Search by tutor name...'})
    )
