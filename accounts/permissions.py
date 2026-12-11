from functools import wraps

from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect

from .models import UserProfile


def get_user_role(user):
    if not user.is_authenticated:
        return None
    if user.is_superuser:
        return UserProfile.ROLE_ADMIN
    profile = getattr(user, 'profile', None)
    if profile is None:
        return None
    return profile.role


def user_is_admin(user):
    return get_user_role(user) == UserProfile.ROLE_ADMIN


def user_is_seller(user):
    role = get_user_role(user)
    return role in (UserProfile.ROLE_ADMIN, UserProfile.ROLE_SELLER)


def role_required(*roles):
    """Require login and one of the given roles (admin/seller)."""
    allowed = set(roles)

    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            role = get_user_role(request.user)
            if role in allowed:
                return view_func(request, *args, **kwargs)
            return redirect('access_denied')
        return _wrapped

    return decorator


def admin_required(view_func):
    return role_required(UserProfile.ROLE_ADMIN)(view_func)


def seller_or_admin_required(view_func):
    return role_required(
        UserProfile.ROLE_ADMIN,
        UserProfile.ROLE_SELLER,
    )(view_func)
