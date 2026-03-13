"""
Views for the licensing system.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from datetime import timedelta
from .models import License
from .forms import LicenseActivationForm, LicenseRenewalForm
from .utils import get_machine_fingerprint, validate_license_format, verify_license_key


def machine_id_view(request):
    """
    API view to get the current machine ID.
    """
    machine_id = get_machine_fingerprint()
    return JsonResponse({'machine_id': machine_id})


def activate_license(request):
    """
    View for activating a license key.
    """
    machine_id = get_machine_fingerprint()

    # Check if there's already a valid license (same logic as middleware)
    existing_license = License.objects.filter(is_active=True, expires_at__gt=timezone.now()).first()

    if existing_license:
        messages.info(request, 'يوجد رخصة سارية المفعول بالفعل.')
        return redirect('home')
    
    if request.method == 'POST':
        form = LicenseActivationForm(request.POST)
        if form.is_valid():
            license_key = form.cleaned_data['license_key']
            
            # Verify the license key format and checksum
            is_valid, message = verify_license_key(license_key)
            if not is_valid:
                messages.error(request, f'مفتاح الرخصة غير صالح: {message}')
                return render(request, 'licensing/activate.html', {'form': form, 'machine_id': machine_id})
            
            # Create or update license with default 365 days duration
            duration_days = 365
            expires_at = timezone.now() + timedelta(days=duration_days)

            # Use update_or_create to handle race conditions atomically
            license, created = License.objects.update_or_create(
                license_key=license_key,
                defaults={
                    'machine_id': machine_id,
                    'activated_at': timezone.now(),
                    'expires_at': expires_at,
                    'is_active': True,
                    'duration_days': duration_days
                }
            )

            messages.success(request, f'تم تفعيل الرخصة بنجاح! صالح لمدة {duration_days} يوم.')
            return redirect('home')
    else:
        form = LicenseActivationForm()
    
    return render(request, 'licensing/activate.html', {
        'form': form, 
        'machine_id': machine_id
    })


def license_expired(request):
    """
    View for expired license notice.
    """
    license = License.objects.filter(is_active=True).first()
    
    context = {
        'license': license,
        'days_left': license.days_left() if license else 0,
    }
    
    return render(request, 'licensing/expired.html', context)


def renew_license(request):
    """
    View for renewing an expired license.
    """
    license = License.objects.filter(is_active=True).first()
    
    if not license:
        messages.warning(request, 'لم يتم العثور على رخصة نشطة. يرجى تفعيل رخصة جديدة.')
        return redirect('licensing:activate')
    
    if request.method == 'POST':
        form = LicenseRenewalForm(request.POST)
        if form.is_valid():
            license_key = form.cleaned_data['license_key']
            machine_id = get_machine_fingerprint()
            
            # Verify the license key format and checksum
            is_valid, message = verify_license_key(license_key)
            if not is_valid:
                messages.error(request, f'مفتاح الرخصة غير صالح: {message}')
                return render(request, 'licensing/renew.html', {'form': form, 'license': license})
            
            # Verify this is the same license or a valid renewal
            if license.license_key == license_key:
                # Same key - just extend
                license.renew()
                messages.success(request, f'تم تجديد الرخصة!')
                return redirect('home')
            else:
                # Different key - check if it's bound to same machine
                existing_key = License.objects.filter(license_key=license_key).first()
                if existing_key:
                    if existing_key.machine_id == machine_id:
                        # Activate the new key
                        existing_key.activated_at = timezone.now()
                        existing_key.is_active = True
                        existing_key.expires_at = timezone.now() + timedelta(days=existing_key.duration_days)
                        existing_key.save()
                        
                        # Deactivate old license
                        license.deactivate()
                        
                        messages.success(request, f'تم تجديد الرخصة بمفتاح جديد!')
                        return redirect('home')
                    else:
                        messages.error(request, 'هذه الرخصة مرتبطة بجهاز مختلف.')
                        return render(request, 'licensing/renew.html', {'form': form, 'license': license})
                else:
                    # New key not in database
                    duration_days = 365
                    
                    # Create new license entry atomically
                    new_license, _ = License.objects.update_or_create(
                        license_key=license_key,
                        defaults={
                            'machine_id': machine_id,
                            'expires_at': timezone.now() + timedelta(days=duration_days),
                            'is_active': True,
                            'duration_days': duration_days
                        }
                    )
                    
                    # Deactivate old license
                    license.deactivate()
                    
                    messages.success(request, f'تم تفعيل رخصة جديدة!')
                    return redirect('home')
    else:
        form = LicenseRenewalForm()
    
    return render(request, 'licensing/renew.html', {'form': form, 'license': license})


def license_status(request):
    """
    View for displaying current license status.
    """
    license = License.objects.filter(is_active=True).first()
    
    if not license:
        return redirect('licensing:activate')
    
    context = {
        'license': license,
        'is_valid': license.is_valid(),
        'days_left': license.days_left(),
        'hours_left': license.hours_left(),
    }
    
    return render(request, 'licensing/status.html', context)
