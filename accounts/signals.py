from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import UserProfile


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def ensure_user_profile(sender, instance, created, **kwargs):
    """Create a profile for every user; superusers default to Admin."""
    if created:
        role = (
            UserProfile.ROLE_ADMIN
            if instance.is_superuser
            else UserProfile.ROLE_SELLER
        )
        UserProfile.objects.create(user=instance, role=role)
        return

    UserProfile.objects.get_or_create(
        user=instance,
        defaults={
            'role': (
                UserProfile.ROLE_ADMIN
                if instance.is_superuser
                else UserProfile.ROLE_SELLER
            ),
        },
    )
