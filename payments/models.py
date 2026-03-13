from django.db import models
from django.contrib.auth import get_user_model
from patients.models import Patient

User = get_user_model()

class Invoice(models.Model):
    PAYMENT_METHOD_CHOICES = [
        ('cash', 'نقدي'),
        ('card', 'بطاقة ائتمان'),
        ('bank_transfer', 'تحويل بنكي'),
        ('check', 'شيك'),
    ]

    SERVICE_TYPE_CHOICES = [
        ('examination', 'كشف'),
        ('consultation', 'استشارة'),
        ('follow_up', 'متابعة'),
    ]

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, verbose_name='المريض')
    doctor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, limit_choices_to={'role': 'doctor'}, related_name='invoices', verbose_name='الطبيب')
    service_type = models.CharField(max_length=20, choices=SERVICE_TYPE_CHOICES, default='examination', verbose_name='نوع الخدمة')
    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='المبلغ')
    invoice_date = models.DateField(verbose_name='تاريخ الفاتورة')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, default='cash', verbose_name='طريقة الدفع')
    description = models.TextField(blank=True, verbose_name='الوصف')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name='أنشأ بواسطة')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإنشاء')

    class Meta:
        verbose_name = 'فاتورة'
        verbose_name_plural = 'الفواتير'
        ordering = ['-invoice_date', '-created_at']

    def __str__(self):
        return f"{self.patient.full_name} - {self.amount} - {self.invoice_date}"
