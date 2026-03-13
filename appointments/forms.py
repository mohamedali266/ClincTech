from django import forms
from .models import Appointment

class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['patient', 'doctor', 'appointment_date', 'appointment_time', 'status', 'notes']
        widgets = {
            'appointment_date': forms.DateInput(attrs={'type': 'date'}),
            'appointment_time': forms.TimeInput(attrs={'type': 'time'}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        # For doctors, remove doctor field and filter patients to their assigned ones
        if user and user.role == 'doctor':
            del self.fields['doctor']
            self.fields['patient'].queryset = self.fields['patient'].queryset.filter(assigned_doctor=user)

        # Set Arabic labels
        self.fields['patient'].label = 'المريض'
        if 'doctor' in self.fields:
            self.fields['doctor'].label = 'الطبيب'
        self.fields['appointment_date'].label = 'تاريخ الموعد'
        self.fields['appointment_time'].label = 'وقت الموعد'
        self.fields['status'].label = 'حالة الموعد'
        self.fields['notes'].label = 'ملاحظات'

        # Set status choices in Arabic
        self.fields['status'].choices = [
            ('pending', 'قيد الانتظار'),
            ('confirmed', 'مؤكد'),
            ('completed', 'مكتمل'),
            ('cancelled', 'ملغي'),
        ]

        for field_name, field in self.fields.items():
            if field_name not in ['patient', 'doctor']:
                field.widget.attrs['class'] = 'form-control'
            else:
                field.widget.attrs['class'] = 'form-select'

        # Filter doctors only
        if 'doctor' in self.fields:
            self.fields['doctor'].queryset = self.fields['doctor'].queryset.filter(role='doctor')
