from django.contrib import admin
from import_export.admin import ImportExportModelAdmin
from accounts.admin import admin_site
from .models import Patient

class PatientAdmin(ImportExportModelAdmin):
    list_display = ('file_number', 'full_name', 'phone', 'email', 'age', 'assigned_doctor', 'created_at')
    list_filter = ('gender', 'assigned_doctor', 'created_at')
    search_fields = ('file_number', 'first_name', 'last_name', 'phone', 'email')
    ordering = ('-created_at',)
    readonly_fields = ('age', 'created_at', 'updated_at')

    fieldsets = (
        ('معلومات الملف', {
            'fields': ('file_number',)
        }),
        ('المعلومات الشخصية', {
            'fields': ('first_name', 'last_name', 'date_of_birth', 'age', 'gender')
        }),
        ('معلومات الاتصال', {
            'fields': ('phone', 'email', 'address')
        }),
        ('المعلومات الطبية', {
            'fields': ('medical_history', 'notes', 'assigned_doctor')
        }),
        ('الطوابع الزمنية', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

admin_site.register(Patient, PatientAdmin)
