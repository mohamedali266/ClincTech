import os
import django
from django.conf import settings

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'clinic_management.settings')
django.setup()

from accounts.models import User

# Create or update superuser
user, created = User.objects.get_or_create(
    username='admin',
    defaults={
        'email': 'admin@example.com',
        'first_name': 'Admin',
        'last_name': 'User',
        'role': 'admin'
    }
)

if created:
    user.set_password('admin123')
    user.is_superuser = True
    user.is_staff = True
    user.save()
    print("Superuser created: admin / admin123")
else:
    user.set_password('admin123')
    user.is_superuser = True
    user.is_staff = True
    user.save()
    print("Superuser password reset: admin / admin123")