from .models import ClinicSettings
from payments.models import Invoice
from django.db import models

def clinic_settings(request):
    settings = ClinicSettings.get_settings()
    return {
        'clinic_settings': settings,
    }

def total_invoice_amount(request):
    total = Invoice.objects.aggregate(total=models.Sum('amount'))['total'] or 0
    return {
        'total_amount': total,
    }
