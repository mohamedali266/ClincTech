from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.http import HttpResponseForbidden
from .models import User
from licensing.models import License

class RestrictedAdminSite(admin.AdminSite):
    def has_permission(self, request):
        """
        Return True if the given HttpRequest has permission to view
        *at least one* page in the admin site.
        """
        return request.user.is_active and request.user.is_staff and request.user.role in ['admin', 'clinic_manager', 'staff']

admin_site = RestrictedAdminSite(name='admin')

class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_active')
    list_filter = ('role', 'is_active', 'is_staff')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('username',)

    fieldsets = UserAdmin.fieldsets + (
        ('معلومات إضافية', {'fields': ('role', 'phone', 'specialization')}),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('معلومات إضافية', {'fields': ('role', 'phone', 'specialization')}),
    )

    def get_fieldsets(self, request, obj=None):
        fieldsets = super().get_fieldsets(request, obj)
        # Translate field labels
        for name, opts in fieldsets:
            if name == 'معلومات إضافية':
                continue
            # Keep original fieldsets but we can customize them
        return fieldsets

# Register the User model with the custom admin site
admin_site.register(User, CustomUserAdmin)

# Register the License model with the custom admin site
from licensing.admin import LicenseAdmin
admin_site.register(License, LicenseAdmin)
