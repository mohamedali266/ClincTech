from django import forms
from .models import Invoice

class InvoiceForm(forms.ModelForm):
    class Meta:
        model = Invoice
        fields = ['patient', 'doctor', 'service_type', 'amount', 'invoice_date', 'payment_method', 'description']
        widgets = {
            'invoice_date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        # Set initial invoice_date to today
        from django.utils import timezone
        if not self.instance.pk:  # Only for new invoices
            self.fields['invoice_date'].initial = timezone.now().date()

        # Set Arabic labels
        self.fields['patient'].label = 'المريض'
        self.fields['doctor'].label = 'الطبيب'
        self.fields['service_type'].label = 'نوع الخدمة'
        self.fields['amount'].label = 'المبلغ'
        self.fields['invoice_date'].label = 'تاريخ الفاتورة'
        self.fields['payment_method'].label = 'طريقة الدفع'
        self.fields['description'].label = 'الوصف'

        # Set choices in Arabic
        self.fields['payment_method'].choices = [
            ('cash', 'نقدي'),
            ('card', 'بطاقة ائتمان'),
            ('bank_transfer', 'تحويل بنكي'),
            ('check', 'شيك'),
        ]
        self.fields['service_type'].choices = [
            ('examination', 'كشف'),
            ('consultation', 'استشارة'),
            ('follow_up', 'متابعة'),
        ]

        for field_name, field in self.fields.items():
            if field_name not in ['patient', 'doctor']:
                field.widget.attrs['class'] = 'form-control'
            else:
                field.widget.attrs['class'] = 'form-select'