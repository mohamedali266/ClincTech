from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True, label='البريد الإلكتروني')
    first_name = forms.CharField(max_length=30, required=True, label='الاسم الأول')
    last_name = forms.CharField(max_length=30, required=True, label='اسم العائلة')
    phone = forms.CharField(max_length=15, required=False, label='رقم الهاتف')
    role = forms.ChoiceField(choices=User.ROLE_CHOICES, required=True, label='الدور')
    specialization = forms.CharField(max_length=100, required=False, label='التخصص', help_text="مطلوب للأطباء")

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'phone', 'role', 'specialization', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'اسم المستخدم'
        self.fields['password1'].label = 'كلمة المرور'
        self.fields['password2'].label = 'تأكيد كلمة المرور'

        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'

    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get('role')
        specialization = cleaned_data.get('specialization')

        if role == 'doctor' and not specialization:
            raise forms.ValidationError("التخصص مطلوب للأطباء.")

        return cleaned_data