from django.contrib import admin
from import_export.admin import ImportExportModelAdmin
from accounts.admin import admin_site
from .models import Appointment

class AppointmentAdmin(ImportExportModelAdmin):
    list_display = ('patient', 'doctor', 'appointment_date', 'appointment_time', 'status')
    list_filter = ('status', 'appointment_date', 'doctor')
    search_fields = ('patient__first_name', 'patient__last_name', 'doctor__first_name', 'doctor__last_name')
    ordering = ('appointment_date', 'appointment_time')
    date_hierarchy = 'appointment_date'

    fieldsets = (
        ('تفاصيل الموعد', {
            'fields': ('patient', 'doctor', 'appointment_date', 'appointment_time', 'status')
        }),
        ('معلومات إضافية', {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
        ('الطوابع الزمنية', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    readonly_fields = ('created_at', 'updated_at')

admin_site.register(Appointment, AppointmentAdmin)
