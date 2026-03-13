"""
Management command to notify about expiring licenses.

This command checks for licenses expiring in 30, 7, and 1 days
and logs appropriate messages.
"""

from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta

from licensing.models import License


class Command(BaseCommand):
    help = 'Check for licenses expiring soon and log notifications'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be notified without making changes',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        
        # Notification thresholds (in days)
        thresholds = [30, 7, 1]
        
        licenses_to_notify = []
        
        for threshold in thresholds:
            target_date = timezone.now() + timedelta(days=threshold)
            target_date_start = target_date.replace(hour=0, minute=0, second=0, microsecond=0)
            target_date_end = target_date.replace(hour=23, minute=59, second=59, microsecond=999)
            
            # Find licenses expiring on this date that haven't been notified for this threshold
            licenses = License.objects.filter(
                is_active=True,
                expires_at__gte=target_date_start,
                expires_at__lte=target_date_end,
                last_notified_days__lt=threshold
            )
            
            for license in licenses:
                licenses_to_notify.append({
                    'license': license,
                    'days_left': threshold,
                })
        
        if not licenses_to_notify:
            self.stdout.write(
                self.style.SUCCESS('No licenses expiring in 30, 7, or 1 days.')
            )
            return
        
        if dry_run:
            self.stdout.write(self.style.WARNING('DRY RUN - No changes will be made'))
        
        for item in licenses_to_notify:
            license = item['license']
            days_left = item['days_left']
            
            self.stdout.write(
                f"License expiring in {days_left} days: "
                f"{license.license_key[:8]}... (expires: {license.expires_at.strftime('%Y-%m-%d')})"
            )
            
            if not dry_run:
                # Update last_notified_days
                license.last_notified_days = days_left
                license.save()
        
        # Group by notification type
        by_threshold = {}
        for item in licenses_to_notify:
            days = item['days_left']
            if days not in by_threshold:
                by_threshold[days] = []
            by_threshold[days].append(item['license'])
        
        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('Summary:'))
        for threshold in sorted(by_threshold.keys(), reverse=True):
            count = len(by_threshold[threshold])
            self.stdout.write(
                f"  {count} license(s) expiring in {threshold} day(s)"
            )
        
        if not dry_run:
            self.stdout.write(
                self.style.SUCCESS('Notifications logged and last_notified_days updated.')
            )
        else:
            self.stdout.write(self.style.WARNING('DRY RUN - No changes made.'))
