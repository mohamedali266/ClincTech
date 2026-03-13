"""
License Middleware for ClinicTech.

This middleware enforces license validation:
- If no valid license exists, redirects to /license/activate/
- If license is expired, allows read-only access
- Blocks all create/edit/delete routes in patients, appointments, and records apps
"""

from django.shortcuts import redirect
from django.urls import reverse
from django.utils import timezone
from django.utils.deprecation import MiddlewareMixin

from .models import License


class LicenseMiddleware(MiddlewareMixin):
    """
    Middleware to enforce license validation and access control.
    """
    
    # URLs that don't require license validation
    EXEMPT_URLS = [
        'licensing:activate',
        'licensing:renew',
        'licensing:expired',
        'licensing:status',
        'licensing:machine_id',
        'admin:login',
        'admin:logout',
        'admin:password_change',
        'admin:password_change_done',
        # Also exempt the raw URL paths
        '/license/activate/',
        '/license/renew/',
        '/license/expired/',
        '/license/status/',
        '/license/machine-id/',
        '/admin/',
    ]
    
    # Apps where create/edit/delete is blocked when expired
    RESTRICTED_APPS = ['patients', 'appointments', 'records']
    
    # HTTP methods that modify data
    WRITE_METHODS = ['POST', 'PUT', 'PATCH', 'DELETE']
    
    def __init__(self, get_response=None):
        super().__init__(get_response)
        self.get_response = get_response
    
    def __call__(self, request):
        # Skip license check for exempt URLs (by path)
        request_path = request.path
        
        # Check if current URL is exempt by path
        EXEMPT_PATHS = [
            '/license/activate/',
            '/license/renew/',
            '/license/expired/',
            '/license/status/',
            '/license/machine-id/',
            '/admin/',
            '/static/',
            '/media/',
        ]
        
        for exempt_path in EXEMPT_PATHS:
            if request_path.startswith(exempt_path):
                return self.get_response(request)
        
        # Also check by URL name
        url_name = request.resolver_match.url_name if request.resolver_match else None
        app_name = request.resolver_match.app_name if request.resolver_match else None
        
        # Check if current URL is exempt by name
        EXEMPT_URL_NAMES = [
            'licensing:activate',
            'licensing:renew',
            'licensing:expired',
            'licensing:status',
            'licensing:machine_id',
            'admin:login',
            'admin:logout',
            'admin:password_change',
            'admin:password_change_done',
        ]
        
        if url_name in EXEMPT_URL_NAMES or f"{app_name}:{url_name}" in EXEMPT_URL_NAMES:
            return self.get_response(request)
        
        # Check if current user is admin - admins bypass license restrictions
        # Now AuthenticationMiddleware has run, so we can check request.user
        if hasattr(request, 'user') and request.user and hasattr(request.user, 'is_authenticated') and request.user.is_authenticated:
            user_role = getattr(request.user, 'role', None)
            if user_role == 'admin':
                # Admin users can bypass license restrictions
                return self.get_response(request)
        
        # Check if license is valid
        license = License.objects.filter(is_active=True, expires_at__gt=timezone.now()).first()

        # No valid license exists - redirect to activation
        if not license:
            # Redirect to activation page
            return redirect('licensing:activate')
        
        # License exists and is valid
        is_expired = license.is_expired()
        
        # If license is expired, enforce read-only mode
        if is_expired:
            # Check if this is a write operation
            if request.method in self.WRITE_METHODS:
                # Check if the request is for a restricted app
                if app_name in self.RESTRICTED_APPS:
                    # Block the operation and redirect to expired page
                    return redirect('licensing:expired')
        
        return self.get_response(request)
