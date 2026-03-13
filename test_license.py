#!/usr/bin/env python
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'clinic_management.settings')
django.setup()

from licensing.models import License
from django.utils import timezone

def test_license_middleware():
    print("Testing License Middleware Changes...")

    # Test 1: Check if active valid license exists
    active_license = License.objects.filter(is_active=True, expires_at__gt=timezone.now()).first()
    print(f"Active valid license found: {active_license is not None}")
    if active_license:
        print(f"License key: {active_license.license_key}")
        print(f"Days left: {active_license.days_left()}")
        print(f"Is valid: {active_license.is_valid()}")
        print(f"Is expired: {active_license.is_expired()}")

    # Test 2: Check old query (should find same license)
    old_query = License.objects.filter(is_active=True).first()
    print(f"\nOld query finds license: {old_query is not None}")
    if old_query:
        print(f"Old query license valid: {old_query.is_valid()}")

    # Test 3: Create expired license to test expired behavior
    from datetime import timedelta
    expired_license = License.objects.create(
        license_key='CLT-EXPIRED-1234-ABCD-EFGH',
        machine_id='expired-machine',
        expires_at=timezone.now() - timedelta(days=1),  # Already expired
        is_active=True,
        duration_days=30
    )
    print(f"\nExpired license created: {expired_license.license_key}")
    print(f"Expired license is_valid(): {expired_license.is_valid()}")
    print(f"Expired license is_expired(): {expired_license.is_expired()}")

    # Test 4: Check if expired license is found by new query
    expired_found = License.objects.filter(is_active=True, expires_at__gt=timezone.now()).filter(pk=expired_license.pk).exists()
    print(f"Expired license found by new query: {expired_found}")

    print("\nTest completed!")

if __name__ == '__main__':
    test_license_middleware()
