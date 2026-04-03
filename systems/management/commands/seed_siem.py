"""
Management command to seed realistic SIEM data
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
import random
import uuid

from systems.models import SecurityLog, ThreatAlert, DetectionRule, Incident


class Command(BaseCommand):
    help = 'Seeds realistic SIEM security data for the dashboard'

    def handle(self, *args, **options):
        self.stdout.write("🔐 Seeding SIEM Security Data...")
        
        # Sample data
        event_types = [
            'Failed Login', 'Successful Login', 'Account Lockout', 'Privilege Escalation',
            'Port Scan', 'Malware Detection', 'Unauthorized Access Attempt', 'Brute Force Attack',
            'SQL Injection Attempt', 'Cross-Site Scripting', 'Buffer Overflow', 'DDoS Attack',
            'Suspicious DNS Query', 'Outbound C2 Communication', 'Data Exfiltration Attempt',
            'Firewall Rule Violation', 'IDS/IPS Alert', 'Certificate Expiry Warning',
            'Configuration Change', 'System Patch Available', 'Memory Threshold Exceeded',
            'Disk Space Warning', 'Network Latency High', 'SSL/TLS Vulnerability',
            'Weak Encryption Detected', 'Unauthorized Software Installed', 'Device Compromised',
            'Botnet Activity', 'Ransomware Pattern Detected', 'Persistence Mechanism Found'
        ]
        
        sources = ['firewall', 'server', 'endpoint', 'router', 'cloud', 'ids']
        ips = ['192.168.1.100', '192.168.1.101', '192.168.1.102', '10.0.0.50', '10.0.0.51', '172.16.0.10']
        external_ips = ['203.0.113.42', '198.51.100.55', '192.0.2.123', '8.8.8.8', '1.1.1.1']
        
        mitre_techniques = [
            ('T1110', 'Brute Force'), ('T1133', 'External Remote Services'), ('T1078', 'Valid Accounts'),
            ('T1566', 'Phishing'), ('T1587', 'Develop Capabilities'), ('T1190', 'Exploit Public-Facing Application'),
            ('T1199', 'Trusted Relationship'), ('T1200', 'Hardware Additions'), ('T1566', 'Phishing'),
            ('T1091', 'Replication Through Removable Media'), ('T1570', 'Lateral Tool Transfer'),
        ]
        
        # Create detection rules
        detection_rules = [
            DetectionRule.objects.get_or_create(
                name='SSH Brute Force Detection',
                defaults={'rule_type': 'sigma', 'pattern': 'failed_login > 5 in 5min', 'severity': 'high'}
            )[0],
            DetectionRule.objects.get_or_create(
                name='Port Scan Detection',
                defaults={'rule_type': 'behavioral', 'pattern': 'syn_packets > 1000/s', 'severity': 'critical'}
            )[0],
            DetectionRule.objects.get_or_create(
                name='SQL Injection Pattern',
                defaults={'rule_type': 'custom', 'pattern': "log CONTAINS 'union select'", 'severity': 'high'}
            )[0],
            DetectionRule.objects.get_or_create(
                name='Malware Signature Match',
                defaults={'rule_type': 'sigma', 'pattern': 'hash_match(virusTotal)', 'severity': 'critical'}
            )[0],
            DetectionRule.objects.get_or_create(
                name='DDoS Attack Pattern',
                defaults={'rule_type': 'behavioral', 'pattern': 'traffic_spike > 500%', 'severity': 'critical'}
            )[0],
        ]
        
        # Generate logs for the last 7 days
        now = timezone.now()
        created_count = 0
        
        for day_offset in range(7):
            day_start = now - timedelta(days=day_offset)
            
            # Generate 30-100 events per day
            events_today = random.randint(30, 100)
            
            for _ in range(events_today):
                # Random timestamp during the day
                hours = random.randint(0, 23)
                minutes = random.randint(0, 59)
                timestamp = day_start.replace(hour=hours, minute=minutes, second=random.randint(0, 59))
                
                # Heavier distribution toward recent events
                if random.random() < 0.7:
                    severity = random.choices(
                        ['critical', 'high', 'medium', 'low'],
                        weights=[15, 25, 35, 25],
                        k=1
                    )[0]
                else:
                    severity = 'low'
                
                log = SecurityLog.objects.create(
                    source=random.choice(sources),
                    severity=severity,
                    event_type=random.choice(event_types),
                    source_ip=random.choice(ips),
                    destination_ip=random.choice(external_ips),
                    message=f"Security event detected on {timestamp.strftime('%Y-%m-%d %H:%M:%S')}",
                    raw_log=f"RAW LOG: timestamp={timestamp} severity={severity} source_ip={random.choice(ips)}"
                )
                
                # Manually set timestamp to avoid auto_now_add
                log.timestamp = timestamp
                log.save()
                created_count += 1
                
                # 30% chance to generate an alert for critical/high events
                if severity in ['critical', 'high'] and random.random() < 0.3:
                    rule = random.choice(detection_rules)
                    alert_status = random.choices(
                        ['new', 'investigating', 'resolved', 'false_positive'],
                        weights=[40, 30, 20, 10],
                        k=1
                    )[0]
                    
                    technique = random.choice(mitre_techniques)
                    
                    ThreatAlert.objects.create(
                        title=f"{log.event_type} - {rule.name}",
                        description=f"Detected: {log.message}",
                        severity=severity,
                        status=alert_status,
                        mitre_technique=technique[0],
                        mitre_tactic=technique[1],
                        source_log=log,
                    )
        
        # Create a few incidents
        incident_titles = [
            'Suspected RDP Brute Force Attack',
            'Potential Ransomware Deployment',
            'Unauthorized Administrator Access',
            'Data Exfiltration Detected',
            'Cross-Site Scripting Attack Attempt',
        ]
        
        for title in incident_titles[:3]:
            Incident.objects.get_or_create(
                title=title,
                defaults={
                    'description': f'Security incident: {title}',
                    'priority': random.choice(['p1', 'p2', 'p3']),
                    'status': random.choice(['open', 'in_progress', 'contained']),
                    'evidence': 'Multiple security events detected',
                }
            )
        
        self.stdout.write(self.style.SUCCESS(
            f'✅ Successfully created {created_count} security logs, {ThreatAlert.objects.count()} alerts, '
            f'and {Incident.objects.count()} incidents'
        ))
