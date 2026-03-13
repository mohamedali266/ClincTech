from django.contrib import admin
from accounts.admin import admin_site
from .models import Invoice

class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['patient', 'doctor', 'service_type', 'amount', 'invoice_date', 'payment_method', 'created_by']
    list_filter = ['invoice_date', 'payment_method', 'service_type', 'created_by', 'doctor']
    search_fields = ['patient__first_name', 'patient__last_name', 'patient__file_number']
    readonly_fields = ['created_at']

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.role == 'staff':
            return qs.filter(created_by=request.user)
        return qs

admin_site.register(Invoice, InvoiceAdmin)
