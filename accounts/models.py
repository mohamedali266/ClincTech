from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('clinic_manager', 'مدير العيادة'),
        ('doctor', 'Doctor'),
        ('staff', 'Staff'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='staff')
    phone = models.CharField(max_length=15, blank=True)
    specialization = models.CharField(max_length=100, blank=True, help_text="For doctors only")

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
