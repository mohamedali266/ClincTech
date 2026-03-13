import os
import django
from django.conf import settings
from django.test import RequestFactory
from django.contrib.auth import get_user_model

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'clinic_management.settings')
django.setup()

from patients.views import patient_create

User = get_user_model()
factory = RequestFactory()

# Test with a doctor user
try:
    doctor = User.objects.filter(role='doctor').first()
    if not doctor:
        doctor = User.objects.create_user(username='test_doctor', password='password', role='doctor')
    request = factory.get('/patients/create/')
    request.user = doctor
    response = patient_create(request)
    print("View executed successfully for doctor. Status code:", response.status_code)
except Exception as e:
    print("Error in view for doctor:", e)

# Test with an admin user
try:
    admin = User.objects.filter(is_superuser=True).first()
    if not admin:
        admin = User.objects.create_superuser(username='test_admin', password='password', email='admin@test.com')
    request = factory.get('/patients/create/')
    request.user = admin
    response = patient_create(request)
    print("View executed successfully for admin. Status code:", response.status_code)
except Exception as e:
    print("Error in view for admin:", e)

print("View testing complete.")
