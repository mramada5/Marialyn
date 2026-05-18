"""
URL configuration for tutoring_system project
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from bookings import views as booking_views

urlpatterns = [
    path('admin/dashboard/', booking_views.admin_dashboard, name='admin_dashboard'),
    path('admin/tutor/<int:tutor_id>/approve/', booking_views.approve_tutor, name='approve_tutor'),
    path('admin/', admin.site.urls),
    path('', include('bookings.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
