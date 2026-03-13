"""
License model for the ClinicTech licensing system.
"""
from django.db import models
from django.utils import timezone
from datetime import timedelta
import hashlib
from .utils import LICENSE_SECRET


class License(models.Model):
    """
    License model for managing software licenses.
    
    Fields:
        license_key: Unique license key (23 characters, CLT-XXXX-XXXX-XXXX-XXXX format)
        machine_id: Machine fingerprint bound to this license
        activated_at: Date and time of activation
        expires_at: Date and time of expiration
        is_active: Whether the license is currently active
        last_notified_days: Days remaining when last notification was sent
    """
    
    license_key = models.CharField(max_length=23, unique=True)
    machine_id = models.CharField(max_length=64)
    activated_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    last_notified_days = models.IntegerField(null=True, blank=True, default=None)
    duration_days = models.IntegerField(default=365, help_text="License duration in days")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'License'
        verbose_name_plural = 'Licenses'
    
    def __str__(self):
        return f"License {self.license_key} - {'Active' if self.is_valid() else 'Inactive'}"
    
    def generate_key_hash(self):
        """Generate a hash for validating this license key."""
        key_material = f"{LICENSE_SECRET}-{self.license_key}-{self.machine_id}"
        return hashlib.sha256(key_material.encode()).hexdigest()[:16]
    
    def is_valid(self):
        """
        Check if the license is valid (not expired and is active).
        
        Returns:
            bool: True if license is valid, False otherwise
        """
        if not self.is_active:
            return False
        return timezone.now() < self.expires_at
    
    def is_expired(self):
        """Check if the license has expired."""
        return timezone.now() >= self.expires_at
    
    def days_left(self):
        """
        Calculate the number of days left until expiration.
        
        Returns:
            int: Number of days remaining, or 0 if expired
        """
        if self.is_expired():
            return 0
        delta = self.expires_at - timezone.now()
        return delta.days
    
    def hours_left(self):
        """
        Calculate the number of hours left until expiration.
        
        Returns:
            int: Number of hours remaining, or 0 if expired
        """
        if self.is_expired():
            return 0
        delta = self.expires_at - timezone.now()
        return int(delta.total_seconds() / 3600)
    
    def activate(self, machine_id):
        """
        Activate the license for a specific machine.
        
        Args:
            machine_id: The machine fingerprint to bind to
        
        Returns:
            bool: True if activation successful, False otherwise
        """
        if self.is_valid() and (self.machine_id == machine_id or not self.machine_id):
            self.machine_id = machine_id
            self.activated_at = timezone.now()
            self.is_active = True
            self.save()
            return True
        return False
    
    def renew(self, duration_days=None):
        """
        Renew the license for additional days.
        
        Args:
            duration_days: Number of days to extend (default: original duration)
        
        Returns:
            bool: True if renewal successful
        """
        if duration_days is None:
            duration_days = self.duration_days
        
        if self.is_expired():
            # Start from now if expired
            self.expires_at = timezone.now() + timedelta(days=duration_days)
        else:
            # Extend from current expiry
            self.expires_at = self.expires_at + timedelta(days=duration_days)
        
        self.is_active = True
        self.last_notified_days = None
        self.save()
        return True
    
    def deactivate(self):
        """Deactivate the license."""
        self.is_active = False
        self.save()
    
    def needs_notification(self):
        """
        Check if a notification should be sent.
        
        Returns:
            bool: True if notification should be sent
        """
        if not self.is_valid() or self.is_expired():
            return False
        
        days_left = self.days_left()
        notification_days = [30, 7, 1]
        
        # Check if we've already notified for this threshold
        if self.last_notified_days in notification_days:
            return False
        
        # Check if we're at a notification threshold
        if days_left in notification_days:
            return True
        
        return False
    
    def should_notify_30_days(self):
        """Check if should notify about 30 days remaining."""
        return self.is_valid() and self.days_left() == 30 and self.last_notified_days != 30
    
    def should_notify_7_days(self):
        """Check if should notify about 7 days remaining."""
        return self.is_valid() and self.days_left() == 7 and self.last_notified_days != 7
    
    def should_notify_1_day(self):
        """Check if should notify about 1 day remaining."""
        return self.is_valid() and self.days_left() == 1 and self.last_notified_days != 1
