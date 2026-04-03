"""
Management command to seed realistic PBX/VoIP data
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
import random

from systems.models import Extension, CallLog, IVRMenu


class Command(BaseCommand):
    help = 'Seeds realistic PBX/VoIP system data'

    def handle(self, *args, **options):
        self.stdout.write("☎️ Seeding PBX/VoIP Data...")
        
        departments = ['Sales', 'Support', 'Engineering', 'Admin', 'HR']
        users = ['Alice', 'Bob', 'Carol', 'David', 'Emma', 'Frank', 'Grace', 'Henry', 'Iris', 'Jack']
        
        # Create extensions
        extensions = []
        for i in range(10):
            ext, _ = Extension.objects.get_or_create(
                number=f'200{i}',
                defaults={
                    'name': f'{users[i]} ({departments[i % len(departments)]})',
                    'department': departments[i % len(departments)],
                    'type': 'user',
                    'status': random.choice(['online', 'offline', 'busy']),
                }
            )
            extensions.append(ext)
        
        # Create call logs
        call_count = 0
        now = timezone.now()
        for _ in range(50):
            started_at = now - timedelta(hours=random.randint(1, 72))
            duration_seconds = random.randint(30, 3600)
            caller = f'{random.randint(100, 999)}{random.randint(1000, 9999)}'
            callee = f'{random.randint(100, 999)}{random.randint(1000, 9999)}'
            
            CallLog.objects.create(
                caller=caller,
                callee=callee,
                extension=random.choice(extensions),
                direction=random.choice(['inbound', 'outbound', 'internal']),
                status=random.choice(['answered', 'missed', 'voicemail']),
                duration_seconds=duration_seconds,
                recording_url=f'http://pbx.local/recordings/{random.randint(1000, 9999)}.wav',
                started_at=started_at,
            )
            call_count += 1
        
        # Create IVR menus
        ivr_count = 0
        for i in range(3):
            IVRMenu.objects.get_or_create(
                name=f'Main IVR {i+1}',
                defaults={
                    'greeting_text': f'Welcome to IVR {i+1}. Press 1 for Sales, 2 for Support, 3 for Engineering',
                    'options': [
                        {'key': '1', 'label': 'Sales', 'action': 'transfer', 'target': '2000'},
                        {'key': '2', 'label': 'Support', 'action': 'transfer', 'target': '2001'},
                        {'key': '3', 'label': 'Engineering', 'action': 'transfer', 'target': '2002'},
                    ],
                    'is_active': True,
                }
            )
            ivr_count += 1
        
        self.stdout.write(self.style.SUCCESS(
            f'✅ Created {len(extensions)} extensions, {call_count} call logs, '
            f'and {ivr_count} IVR menus'
        ))