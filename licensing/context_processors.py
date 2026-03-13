"""
Context processor for license information.
"""
from .models import License


def license_context(request):
    """
    Context processor to add license information to all templates.
    """
    license = License.objects.filter(is_active=True).first()
    
    if license and license.is_valid():
        return {
            'license': license,
            'license_days_left': license.days_left(),
            'license_is_valid': True,
            'license_is_expired': license.is_expired(),
        }
    else:
        return {
            'license': None,
            'license_days_left': 0,
            'license_is_valid': False,
            'license_is_expired': True,
        }
