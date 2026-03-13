from django.contrib import admin
from accounts.admin import admin_site
from .models import ClinicSettings

class ClinicSettingsAdmin(admin.ModelAdmin):
    list_display = ['clinic_name', 'navbar_color']
    readonly_fields = ['id']

    fieldsets = (
        ('معلومات أساسية', {
            'fields': ('clinic_name', 'logo', 'navbar_color')
        }),
        ('معلومات الفوتر', {
            'fields': ('description', 'address', 'phone', 'email', 'working_hours', 'show_footer')
        }),
    )

    def has_add_permission(self, request):
        # Only allow one instance
        return not ClinicSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

admin_site.register(ClinicSettings, ClinicSettingsAdmin)
