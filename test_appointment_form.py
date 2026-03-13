import os
import django
from django.conf import settings

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'clinic_management.settings')
django.setup()

from django.contrib.auth import get_user_model
from appointments.forms import AppointmentForm

User = get_user_model()

# Test with a doctor user
try:
    doctor = User.objects.filter(role='doctor').first()
    if not doctor:
        print("No doctor user found. Creating one for testing.")
        doctor = User.objects.create_user(username='test_doctor', password='password', role='doctor')
    form = AppointmentForm(user=doctor)
    print("Form initialized successfully for doctor. Fields:", list(form.fields.keys()))
except Exception as e:
    print("Error initializing form for doctor:", e)

# Test with an admin user (assuming role='admin' or similar)
try:
    admin = User.objects.filter(is_superuser=True).first()
    if not admin:
        print("No admin user found. Creating one for testing.")
        admin = User.objects.create_superuser(username='test_admin', password='password', email='admin@test.com')
    form = AppointmentForm(user=admin)
    print("Form initialized successfully for admin. Fields:", list(form.fields.keys()))
except Exception as e:
    print("Error initializing form for admin:", e)

print("Testing complete.")
