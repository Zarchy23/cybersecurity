"""
Management command to seed realistic Hacking Lab data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
import random

from systems.models import Lab, LabSubmission, CTFTeam


class Command(BaseCommand):
    help = 'Seeds realistic Ethical Hacking Lab data'

    def handle(self, *args, **options):
        self.stdout.write("🧪 Seeding Hacking Lab Data...")
        
        lab_templates = [
            {
                'name': 'Active Directory Exploitation',
                'category': 'ad',
                'difficulty': 'advanced',
                'description': 'Exploit misconfigured Active Directory environment',
                'points': 500,
                'flag': 'flag{AD_COMPROMISE_SUCCESS}',
            },
            {
                'name': 'SQL Injection Challenge',
                'category': 'web',
                'difficulty': 'intermediate',
                'description': 'Extract database contents via SQL injection',
                'points': 300,
                'flag': 'flag{SQL_INJECTION_PWNED}',
            },
            {
                'name': 'Buffer Overflow Binary',
                'category': 'binary',
                'difficulty': 'expert',
                'description': 'Exploit buffer overflow in vulnerable binary',
                'points': 750,
                'flag': 'flag{BUFFER_OVERFLOW_OWNED}',
            },
            {
                'name': 'Web App Penetration Test',
                'category': 'web',
                'difficulty': 'intermediate',
                'description': 'Find OWASP Top 10 vulnerabilities in web app',
                'points': 400,
                'flag': 'flag{OWASP_PWNED}',
            },
            {
                'name': 'Cloud Misconfiguration',
                'category': 'cloud',
                'difficulty': 'advanced',
                'description': 'Exploit AWS S3 and IAM misconfigurations',
                'points': 600,
                'flag': 'flag{AWS_COMPROMISE}',
            },
            {
                'name': 'Network Enumeration',
                'category': 'network',
                'difficulty': 'beginner',
                'description': 'Scan and enumerate network services',
                'points': 200,
                'flag': 'flag{NETWORK_MAPPED}',
            },
            {
                'name': 'SCADA/ICS Attack',
                'category': 'scada',
                'difficulty': 'expert',
                'description': 'Compromise industrial control systems',
                'points': 1000,
                'flag': 'flag{SCADA_PWNED}',
            },
            {
                'name': 'Mobile App Security',
                'category': 'mobile',
                'difficulty': 'advanced',
                'description': 'Exploit vulnerabilities in mobile application',
                'points': 500,
                'flag': 'flag{MOBILE_HACKED}',
            },
            {
                'name': 'Forensics Investigation',
                'category': 'forensics',
                'difficulty': 'advanced',
                'description': 'Analyze compromised system and find evidence',
                'points': 450,
                'flag': 'flag{FORENSICS_SOLVED}',
            },
            {
                'name': 'Kerberos Golden Ticket',
                'category': 'ad',
                'difficulty': 'expert',
                'description': 'Create and use Kerberos golden ticket',
                'points': 800,
                'flag': 'flag{GOLDEN_TICKET}',
            },
        ]
        
        # Create labs
        labs = []
        for template in lab_templates:
            lab, created = Lab.objects.get_or_create(
                name=template['name'],
                defaults={
                    'category': template['category'],
                    'difficulty': template['difficulty'],
                    'description': template['description'],
                    'points': template['points'],
                    'flag': template['flag'],
                    'hints': ['Hint 1', 'Hint 2', 'Hint 3'],
                    'is_active': True,
                }
            )
            labs.append(lab)
        
        # Create CTF teams
        teams = []
        for i in range(3):
            team, created = CTFTeam.objects.get_or_create(
                name=f'Team {chr(65+i)}',
                defaults={'score': random.randint(1000, 5000)}
            )
            teams.append(team)
        
        # Create submissions
        submission_count = 0
        for lab in labs:
            for _ in range(random.randint(3, 8)):
                # 60% success rate
                is_correct = random.random() < 0.6
                points = lab.points if is_correct else 0
                
                try:
                    user = User.objects.first()
                    if user:
                        submission = LabSubmission.objects.create(
                            user=user,
                            lab=lab,
                            submitted_flag=lab.flag if is_correct else 'wrong_flag',
                            is_correct=is_correct,
                            points_earned=points,
                        )
                        submission_count += 1
                except:
                    pass
        
        self.stdout.write(self.style.SUCCESS(
            f'✅ Created {len(labs)} labs, {len(teams)} teams, and {submission_count} submissions'
        ))
