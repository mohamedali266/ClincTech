from django.contrib import admin
from import_export.admin import ImportExportModelAdmin
from accounts.admin import admin_site
from .models import MedicalRecord, TestResult, Allergy, CurrentMedication

class TestResultInline(admin.TabularInline):
    model = TestResult
    extra = 0

class MedicalRecordAdmin(ImportExportModelAdmin):
    list_display = ('patient', 'doctor', 'visit_date', 'diagnosis')
    list_filter = ('visit_date', 'doctor')
    search_fields = ('patient__first_name', 'patient__last_name', 'diagnosis')
    ordering = ('-visit_date',)
    date_hierarchy = 'visit_date'
    inlines = [TestResultInline]

    fieldsets = (
        ('معلومات الزيارة', {
            'fields': ('patient', 'doctor', 'visit_date')
        }),
        ('التفاصيل الطبية', {
            'fields': ('diagnosis', 'symptoms', 'treatment', 'prescription')
        }),
        ('معلومات إضافية', {
            'fields': ('notes', 'follow_up_date'),
            'classes': ('collapse',)
        }),
        ('الطوابع الزمنية', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    readonly_fields = ('created_at', 'updated_at')

class TestResultAdmin(ImportExportModelAdmin):
    list_display = ('test_name', 'medical_record', 'test_date', 'result')
    list_filter = ('test_date',)
    search_fields = ('test_name', 'medical_record__patient__first_name', 'medical_record__patient__last_name')
    ordering = ('-test_date',)
    date_hierarchy = 'test_date'

    fieldsets = (
        ('معلومات التحليل', {
            'fields': ('medical_record', 'test_name', 'test_date')
        }),
        ('النتائج', {
            'fields': ('result', 'normal_range', 'notes', 'attachment')
        }),
    )


class AllergyAdmin(ImportExportModelAdmin):
    list_display = ('patient', 'allergen', 'reaction', 'severity', 'diagnosed_date')
    list_filter = ('severity', 'diagnosed_date')
    search_fields = ('patient__first_name', 'patient__last_name', 'allergen', 'reaction')
    ordering = ('-severity', 'allergen')
    date_hierarchy = 'diagnosed_date'

    fieldsets = (
        ('معلومات المريض', {
            'fields': ('patient',)
        }),
        ('تفاصيل الحساسية', {
            'fields': ('allergen', 'reaction', 'severity', 'diagnosed_date')
        }),
        ('معلومات إضافية', {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
    )


class CurrentMedicationAdmin(ImportExportModelAdmin):
    list_display = ('patient', 'medication_name', 'dosage', 'frequency', 'start_date', 'is_active')
    list_filter = ('is_active', 'frequency', 'start_date')
    search_fields = ('patient__first_name', 'patient__last_name', 'medication_name', 'reason')
    ordering = ('-start_date',)
    date_hierarchy = 'start_date'

    fieldsets = (
        ('معلومات المريض', {
            'fields': ('patient',)
        }),
        ('تفاصيل العلاج', {
            'fields': ('medication_name', 'dosage', 'frequency', 'reason')
        }),
        ('مدة العلاج', {
            'fields': ('start_date', 'end_date', 'is_active')
        }),
        ('معلومات إضافية', {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
    )


admin_site.register(MedicalRecord, MedicalRecordAdmin)
admin_site.register(TestResult, TestResultAdmin)
admin_site.register(Allergy, AllergyAdmin)
admin_site.register(CurrentMedication, CurrentMedicationAdmin)
