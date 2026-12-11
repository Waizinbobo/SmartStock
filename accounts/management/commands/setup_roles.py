from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from accounts.models import UserProfile

User = get_user_model()


class Command(BaseCommand):
    help = 'Create demo Admin/Seller users and ensure all users have profiles.'

    def handle(self, *args, **options):
        for user in User.objects.all():
            profile, created = UserProfile.objects.get_or_create(
                user=user,
                defaults={
                    'role': (
                        UserProfile.ROLE_ADMIN
                        if user.is_superuser
                        else UserProfile.ROLE_SELLER
                    ),
                },
            )
            if created:
                self.stdout.write(f'Created profile for {user.username}')
            elif user.is_superuser and profile.role != UserProfile.ROLE_ADMIN:
                profile.role = UserProfile.ROLE_ADMIN
                profile.save(update_fields=['role'])
                self.stdout.write(f'Set Admin role for superuser {user.username}')

        demos = [
            {
                'email': 'admin@smartstock.com',
                'name': 'System Admin',
                'password': 'admin123',
                'role': UserProfile.ROLE_ADMIN,
                'is_staff': True,
                'is_superuser': True,
            },
            {
                'email': 'seller@smartstock.com',
                'name': 'Demo Seller',
                'password': 'seller123',
                'role': UserProfile.ROLE_SELLER,
                'is_staff': False,
                'is_superuser': False,
            },
        ]

        for demo in demos:
            user, created = User.objects.get_or_create(
                username=demo['email'],
                defaults={
                    'email': demo['email'],
                    'first_name': demo['name'],
                    'is_staff': demo['is_staff'],
                    'is_superuser': demo['is_superuser'],
                },
            )
            if created:
                user.set_password(demo['password'])
                user.save()
                self.stdout.write(self.style.SUCCESS(
                    f'Created {demo["role"]} user: {demo["email"]} / {demo["password"]}'
                ))
            else:
                self.stdout.write(f'User already exists: {demo["email"]}')

            profile, _ = UserProfile.objects.get_or_create(user=user)
            profile.role = demo['role']
            profile.save(update_fields=['role'])
