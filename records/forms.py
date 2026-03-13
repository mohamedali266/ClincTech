from django import forms
from .models import MedicalRecord, TestResult, Allergy, CurrentMedication

class MedicalRecordForm(forms.ModelForm):
    class Meta:
        model = MedicalRecord
        fields = ['patient', 'doctor', 'visit_date', 'diagnosis', 'symptoms', 'treatment', 'prescription', 'notes', 'follow_up_date']
        widgets = {
            'visit_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'follow_up_date': forms.DateInput(attrs={'type': 'date'}),
            'diagnosis': forms.Textarea(attrs={'rows': 2}),
            'symptoms': forms.Textarea(attrs={'rows': 3}),
            'treatment': forms.Textarea(attrs={'rows': 3}),
            'prescription': forms.Textarea(attrs={'rows': 3}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field_name not in ['patient', 'doctor']:
                field.widget.attrs['class'] = 'form-control'
            else:
                field.widget.attrs['class'] = 'form-select'

        # Filter doctors only
        self.fields['doctor'].queryset = self.fields['doctor'].queryset.filter(role='doctor')

class TestResultForm(forms.ModelForm):
    class Meta:
        model = TestResult
        fields = ['test_name', 'test_type', 'test_date', 'result', 'normal_range', 'unit', 'is_normal', 'notes', 'attachment', 'performed_by', 'lab_name']
        widgets = {
            'test_date': forms.DateInput(attrs={'type': 'date'}),
            'result': forms.Textarea(attrs={'rows': 2}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field_name == 'attachment':
                continue
            elif field_name == 'is_normal':
                field.widget.attrs['class'] = 'form-check-input'
            elif field_name == 'test_type':
                field.widget.attrs['class'] = 'form-select'
            else:
                field.widget.attrs['class'] = 'form-control'


class AllergyForm(forms.ModelForm):
    class Meta:
        model = Allergy
        fields = ['patient', 'allergen', 'reaction', 'severity', 'diagnosed_date', 'notes']
        widgets = {
            'diagnosed_date': forms.DateInput(attrs={'type': 'date'}),
            'reaction': forms.Textarea(attrs={'rows': 3}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field_name == 'patient':
                field.widget.attrs['class'] = 'form-select'
            elif field_name == 'severity':
                field.widget.attrs['class'] = 'form-select'
            else:
                field.widget.attrs['class'] = 'form-control'


class CurrentMedicationForm(forms.ModelForm):
    class Meta:
        model = CurrentMedication
        fields = ['patient', 'medication_name', 'dosage', 'frequency', 'start_date', 'end_date', 'prescribed_by', 'reason', 'is_active', 'notes']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
            'reason': forms.Textarea(attrs={'rows': 2}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field_name == 'patient':
                field.widget.attrs['class'] = 'form-select'
            elif field_name == 'frequency':
                field.widget.attrs['class'] = 'form-select'
            elif field_name == 'prescribed_by':
                field.widget.attrs['class'] = 'form-select'
                field.queryset = field.queryset.filter(role='doctor')
            elif field_name == 'is_active':
                field.widget.attrs['class'] = 'form-check-input'
            else:
                field.widget.attrs['class'] = 'form-control'