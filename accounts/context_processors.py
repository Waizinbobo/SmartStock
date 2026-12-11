from .permissions import get_user_role, user_is_admin
from .models import UserProfile


def role_context(request):
    user = getattr(request, 'user', None)
    role = get_user_role(user) if user else None
    return {
        'user_role': role,
        'is_admin_user': bool(user and user_is_admin(user)),
        'is_seller_user': role == UserProfile.ROLE_SELLER,
        'ROLE_ADMIN': UserProfile.ROLE_ADMIN,
        'ROLE_SELLER': UserProfile.ROLE_SELLER,
    }
