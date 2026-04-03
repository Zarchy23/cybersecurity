from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from chatbot.models import UserProfile
import getpass

class Command(BaseCommand):
    help = 'Create an admin user for the chatbot system'

    def add_arguments(self, parser):
        parser.add_argument('--username', type=str, help='Admin username')
        parser.add_argument('--email', type=str, help='Admin email')
        parser.add_argument('--password', type=str, help='Admin password')

    def handle(self, *args, **options):
        username = options.get('username') or input('Username: ')
        email = options.get('email') or input('Email: ')
        password = options.get('password') or getpass.getpass('Password: ')

        # Check if user already exists
        if User.objects.filter(username=username).exists():
            self.stdout.write(self.style.ERROR(f'User "{username}" already exists'))
            return

        # Create user
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            is_staff=True,
            is_superuser=True
        )

        # Create user profile
        profile = UserProfile.objects.create(
            user=user,
            is_admin=True,
            full_name=username.title()
        )

        self.stdout.write(self.style.SUCCESS(f'Admin user "{username}" created successfully'))
        self.stdout.write(f'Email: {email}')
        self.stdout.write(f'Password: {"*" * len(password)}')
