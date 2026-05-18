from .models import Tutor


def user_role_info(request):
    """Add user role info to all templates."""
    is_tutor = False
    if request.user.is_authenticated:
        try:
            request.user.tutor_profile
            is_tutor = True
        except Tutor.DoesNotExist:
            is_tutor = False

    return {
        'is_tutor': is_tutor,
        'is_admin': request.user.is_staff if request.user.is_authenticated else False,
    }
