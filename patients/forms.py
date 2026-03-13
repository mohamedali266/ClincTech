from django import forms
from .models import Patient

class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ['first_name', 'last_name', 'date_of_birth', 'gender', 'phone', 'email', 'address', 'medical_history', 'notes', 'assigned_doctor']
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'medical_history': forms.Textarea(attrs={'rows': 3}),
            'notes': forms.Textarea(attrs={'rows': 3}),
            'address': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        # For doctors, remove assigned_doctor field as they can only assign to themselves
        if user and user.role == 'doctor':
            del self.fields['assigned_doctor']

        # Set Arabic labels
        self.fields['first_name'].label = 'الاسم الأول'
        self.fields['last_name'].label = 'اسم العائلة'
        self.fields['date_of_birth'].label = 'تاريخ الميلاد'
        self.fields['gender'].label = 'الجنس'
        self.fields['phone'].label = 'رقم الهاتف'
        self.fields['email'].label = 'البريد الإلكتروني'
        self.fields['address'].label = 'العنوان'
        self.fields['medical_history'].label = 'التاريخ الطبي'
        self.fields['notes'].label = 'ملاحظات'
        if 'assigned_doctor' in self.fields:
            self.fields['assigned_doctor'].label = 'الطبيب المسؤول'

        # Set gender choices in Arabic
        self.fields['gender'].choices = [
            ('M', 'ذكر'),
            ('F', 'أنثى'),
        ]

        for field_name, field in self.fields.items():
            if field_name != 'assigned_doctor':
                field.widget.attrs['class'] = 'form-control'
            else:
                field.widget.attrs['class'] = 'form-select'

        # Filter doctors only
        if 'assigned_doctor' in self.fields:
            self.fields['assigned_doctor'].queryset = self.fields['assigned_doctor'].queryset.filter(role='doctor')
