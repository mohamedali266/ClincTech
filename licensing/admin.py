"""
Admin configuration for the licensing app.
"""
from django.contrib import admin
from .models import License


class LicenseAdmin(admin.ModelAdmin):
    """
    Admin configuration for License model.
    """
    list_display = [
        'license_key', 
        'machine_id', 
        'activated_at', 
        'expires_at', 
        'is_active',
        'days_left'
    ]
    list_filter = ['is_active', 'activated_at', 'expires_at']
    search_fields = ['license_key', 'machine_id']
    readonly_fields = [
        'license_key', 
        'machine_id', 
        'activated_at', 
        'last_notified_days'
    ]
    ordering = ['-activated_at']
    
    def days_left(self, obj):
        """Display days left before expiration."""
        return obj.days_left()
    days_left.short_description = 'Days Left'
    
    def has_add_permission(self, request):
        """Prevent adding new licenses through admin."""
        return False


admin.site.register(License, LicenseAdmin)
