# Online Tutoring Booking Management System

A unique and polished Django platform for secure student, tutor, and administrator workflows.

## Core Features
- User registration and authentication for students, parents/guardians, tutors, and admins
- Profile management for all users: create, view, and update personal or tutor profiles
- Tutor search and filtering by subject, grade level, specialization, and availability
- Detailed tutor profile viewing with qualifications, experience, and ratings
- Tutoring session booking and scheduling with date/time selection
- Booking management with rescheduling, cancellation, and notification support
- Tutor availability control and booking request workflow
- Ratings and feedback system for tutors and booking history tracking
- Administrative monitoring, reporting, and account management tools

## User Capabilities
- Students and parents/guardians can register, log in securely, manage profiles, search tutors, book sessions, reschedule/cancel bookings, receive notifications, and review past sessions.
- Tutors can register securely, create/update profiles, manage availability schedules, receive and accept/reject booking requests, suggest alternative schedules, and view ratings and feedback.
- Administrators can log in to the dashboard, manage accounts, approve tutors, monitor bookings and feedback, suspend users, and generate reports.

## Project Structure
- `manage.py`
- `tutoring_system/` - Django project settings and URLs
- `bookings/` - main app with models, views, templates, forms
- `static/css/style.css` - basic styling
- `requirements.txt`

## Setup Instructions
1. Create and activate a Python virtual environment:
   - `python -m venv venv`
   - `venv\Scripts\activate`

2. Install dependencies:
   - `pip install -r requirements.txt`

3. Run database migrations:
   - `python manage.py makemigrations`
   - `python manage.py migrate`

4. Create a superuser for admin access:
   - `python manage.py createsuperuser`
   - Or use the custom command to create an admin user with default credentials:
     `python manage.py create_admin --username admin --email admin@example.com --password Admin1234`

5. Start the development server:
   - `python manage.py runserver`

6. Open the app in a browser:
   - `http://127.0.0.1:8000/`

7. Access the Django admin:
   - `http://127.0.0.1:8000/admin/`

## Notes
- Tutor accounts require admin approval.
- Student users can search tutors, book sessions, and leave reviews.
- Tutors can accept/reject bookings and manage availability.
- Admin can approve tutors and view site activity.
