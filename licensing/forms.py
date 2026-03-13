"""
Forms for the licensing system.
"""
from django import forms
from .models import License
from .utils import validate_license_format


class LicenseActivationForm(forms.Form):
    """
    Form for activating a license key.
    """
    license_key = forms.CharField(
        max_length=23,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'CLT-XXXX-XXXX-XXXX-XXXX',
            'autocomplete': 'off',
            'style': 'font-family: monospace; letter-spacing: 1px;',
        }),
        help_text='أدخل مفتاح الرخصة المكون من 23 حرفاً'
    )
    
    def clean_license_key(self):
        """Validate the license key format."""
        license_key = self.cleaned_data['license_key'].strip().upper()
        
        # Remove any spaces
        license_key = license_key.replace(' ', '')
        
        # Validate format
        if not validate_license_format(license_key):
            raise forms.ValidationError(
                'شكل مفتاح الرخصة غير صحيح. يرجى إدخال مفتاح صالح بالصيغة: '
                'CLT-XXXX-XXXX-XXXX-XXXX (23 حرفاً)'
            )
        
        # Additional validation: check each segment
        parts = license_key.split('-')
        if len(parts) != 5:
            raise forms.ValidationError('يجب أن يتكون مفتاح الرخصة من 5 أجزاء مفصولة بشرطات.')
        
        # Check that segments are not all zeros or identical
        segments = parts[1:]  # Skip the 'CLT' prefix
        if len(set(segments)) == 1:
            raise forms.ValidationError('مفتاح الرخصة غير صالح: الأجزاء متطابقة.')
        
        return license_key


class LicenseRenewalForm(forms.Form):
    """
    Form for renewing a license.
    """
    license_key = forms.CharField(
        max_length=23,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'CLT-XXXX-XXXX-XXXX-XXXX',
            'autocomplete': 'off',
            'style': 'font-family: monospace; letter-spacing: 1px;',
        }),
        help_text='أدخل مفتاح الرخصة التجديدي أو مفتاح جديد.'
    )
    
    def clean_license_key(self):
        """Validate the license key format."""
        license_key = self.cleaned_data['license_key'].strip().upper()
        
        # Remove any spaces
        license_key = license_key.replace(' ', '')
        
        # Validate format
        if not validate_license_format(license_key):
            raise forms.ValidationError(
                'شكل مفتاح الرخصة غير صحيح. يرجى إدخال مفتاح صالح بالصيغة: '
                'CLT-XXXX-XXXX-XXXX-XXXX (23 حرفاً)'
            )
        
        # Additional validation
        parts = license_key.split('-')
        if len(parts) != 5:
            raise forms.ValidationError('يجب أن يتكون مفتاح الرخصة من 5 أجزاء مفصولة بشرطات.')
        
        # Check that segments are not all zeros or identical
        segments = parts[1:]
        if len(set(segments)) == 1:
            raise forms.ValidationError('مفتاح الرخصة غير صالح: الأجزاء متطابقة.')
        
        return license_key
