"""Seed all 10 enterprise systems with realistic demo data."""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import date, time, timedelta
import random, uuid, hashlib

from systems.models import (
    SecurityLog, ThreatAlert, DetectionRule, Incident,
    Lab, LabSubmission, CTFTeam,
    Doctor, Patient, Appointment,
    Warehouse, Product, Supplier, StockMovement, IoTSensor,
    Wallet, Transaction, FraudAlert,
    Course, Enrollment, Quiz, QuizAttempt, Certificate,
    Company, JobListing, Resume, JobApplication,
    Extension, CallLog, IVRMenu,
    Employee, AttendanceRecord, Camera,
)


class Command(BaseCommand):
    help = 'Seed all 10 enterprise systems with demo data'

    def handle(self, *args, **options):
        self.stdout.write('Seeding enterprise systems...')

        # Ensure admin user
        admin, _ = User.objects.get_or_create(username='admin', defaults={'is_staff': True, 'is_superuser': True, 'email': 'admin@enterprise.local'})
        admin.set_password('admin123')
        admin.save()

        users = [admin]
        for i in range(1, 6):
            u, _ = User.objects.get_or_create(username=f'user{i}', defaults={'email': f'user{i}@enterprise.local', 'first_name': f'User', 'last_name': f'{i}'})
            u.set_password('pass123')
            u.save()
            users.append(u)

        self._seed_siem()
        self._seed_hacking_lab(users)
        self._seed_appointments()
        self._seed_inventory(users)
        self._seed_payments(users)
        self._seed_training(users)
        self._seed_jobs(users)
        self._seed_pbx(users)
        self._seed_attendance()
        self.stdout.write(self.style.SUCCESS('All 10 systems seeded successfully!'))

    def _seed_siem(self):
        if SecurityLog.objects.exists():
            self.stdout.write('  SIEM already seeded, skipping.')
            return
        self.stdout.write('  Seeding SIEM...')
        events = ['Failed SSH Login', 'Brute Force Attempt', 'Port Scan Detected', 'Malware Download', 'Privilege Escalation',
                  'SQL Injection Attempt', 'XSS Attack', 'DDoS Traffic Spike', 'Unauthorized Access', 'Data Exfiltration',
                  'Phishing Email Detected', 'Lateral Movement', 'C2 Beacon', 'Ransomware Activity', 'DNS Tunneling']
        sources = ['firewall', 'server', 'endpoint', 'router', 'cloud', 'ids']
        severities = ['low', 'medium', 'high', 'critical']
        for i in range(80):
            SecurityLog.objects.create(
                source=random.choice(sources),
                source_ip=f'10.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(1,254)}',
                destination_ip=f'192.168.{random.randint(1,10)}.{random.randint(1,254)}',
                severity=random.choices(severities, weights=[30, 35, 25, 10])[0],
                event_type=random.choice(events),
                message=f'Security event detected from source at {timezone.now() - timedelta(hours=random.randint(0,72))}',
                raw_log=f'raw_log_data_{uuid.uuid4().hex[:12]}'
            )

        tactics = ['Initial Access', 'Execution', 'Persistence', 'Privilege Escalation', 'Defense Evasion', 'Credential Access', 'Discovery', 'Lateral Movement', 'Collection', 'Exfiltration']
        techniques = ['T1566 Phishing', 'T1059 Command Line', 'T1547 Boot Autostart', 'T1068 Exploitation', 'T1070 Indicator Removal', 'T1110 Brute Force', 'T1046 Network Scan', 'T1021 Remote Services', 'T1005 Local Data', 'T1041 Exfil Over C2']
        for i in range(15):
            ThreatAlert.objects.create(
                title=f'Alert: {random.choice(events)}',
                description=f'Automated detection triggered for suspicious activity on the network.',
                severity=random.choice(severities),
                status=random.choice(['new', 'new', 'investigating', 'resolved']),
                mitre_tactic=random.choice(tactics),
                mitre_technique=random.choice(techniques),
            )

        rule_names = ['SSH Brute Force > 5 attempts', 'Port Scan from Single IP', 'Outbound DNS > 500 queries/min', 'Admin Login Outside Hours', 'Large File Upload > 100MB', 'Tor Exit Node Connection', 'Suspicious PowerShell', 'Mimikatz Detection']
        for name in rule_names:
            DetectionRule.objects.create(name=name, description=f'Detection rule for {name}', rule_type=random.choice(['sigma', 'custom', 'behavioral']),
                                        pattern=f'event.type == "*" AND severity >= "medium"', severity=random.choice(severities), hits=random.randint(0, 200))

        for i in range(5):
            Incident.objects.create(title=f'INC-{1000+i}: {random.choice(events)}', description='Incident requiring investigation.',
                                    priority=random.choice(['p1', 'p2', 'p3', 'p4']), status=random.choice(['open', 'in_progress', 'contained']))

    def _seed_hacking_lab(self, users):
        if Lab.objects.exists():
            self.stdout.write('  Hacking Lab already seeded, skipping.')
            return
        self.stdout.write('  Seeding Hacking Lab...')
        labs_data = [
            ('SQL Injection 101', 'web', 'beginner', 100, 'FLAG{sql_injection_basics}', ['Try single quote in login', 'UNION SELECT is your friend']),
            ('XSS Playground', 'web', 'beginner', 100, 'FLAG{xss_alert_1}', ['Try <script> tag', 'Check input reflection']),
            ('SSRF Explorer', 'web', 'intermediate', 200, 'FLAG{ssrf_internal_access}', ['Try accessing internal IPs']),
            ('AD Kerberoasting', 'ad', 'advanced', 300, 'FLAG{kerberos_ticket_cracked}', ['Use GetUserSPNs.py', 'Hashcat mode 13100']),
            ('Buffer Overflow', 'binary', 'advanced', 350, 'FLAG{stack_smashed}', ['Find the offset with pattern_create']),
            ('Cloud IAM Exploit', 'cloud', 'intermediate', 250, 'FLAG{iam_privilege_escalated}', ['Check for overly permissive roles']),
            ('Network Pivoting', 'network', 'expert', 500, 'FLAG{pivoted_to_internal}', ['Use SSH tunneling', 'proxychains is helpful']),
            ('Forensics: Memory Dump', 'forensics', 'intermediate', 200, 'FLAG{volatility_master}', ['Use Volatility framework']),
            ('SCADA HMI Attack', 'scada', 'expert', 500, 'FLAG{plc_compromised}', ['Modbus protocol analysis']),
            ('Docker Escape', 'web', 'advanced', 400, 'FLAG{container_breakout}', ['Check for privileged mode']),
        ]
        for name, cat, diff, pts, flag, hints in labs_data:
            Lab.objects.create(name=name, description=f'Complete the {name} challenge to capture the flag.',
                               category=cat, difficulty=diff, points=pts, flag=flag, hints=hints, completions=random.randint(0, 50))

        for tname in ['Red Hawks', 'Binary Bandits', 'Null Pointers', 'Shadow Ops']:
            team = CTFTeam.objects.create(name=tname, score=random.randint(200, 2000))
            team.members.add(*random.sample(users, min(3, len(users))))

    def _seed_appointments(self):
        if Doctor.objects.exists():
            self.stdout.write('  Appointments already seeded, skipping.')
            return
        self.stdout.write('  Seeding Appointments...')
        specs = ['Cardiology', 'Dermatology', 'Neurology', 'Pediatrics', 'Orthopedics', 'General Practice']
        doctors = []
        for i, spec in enumerate(specs):
            d = Doctor.objects.create(name=f'Doctor {chr(65+i)}', specialization=spec, email=f'dr{chr(97+i)}@hospital.local',
                                       phone=f'+1-555-{100+i:04d}', available_days=['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'], slot_duration=30)
            doctors.append(d)

        patients = []
        names = ['Alice Johnson', 'Bob Smith', 'Carol Davis', 'David Lee', 'Emma Wilson', 'Frank Miller', 'Grace Chen', 'Henry Brown']
        for i, name in enumerate(names):
            p = Patient.objects.create(name=name, email=f'{name.split()[0].lower()}@email.com', phone=f'+1-555-{200+i:04d}',
                                        date_of_birth=date(1985 + i, (i % 12) + 1, (i % 28) + 1), insurance_provider=random.choice(['BlueCross', 'Aetna', 'UnitedHealth', 'Cigna']))
            patients.append(p)

        today = date.today()
        statuses = ['scheduled', 'confirmed', 'completed', 'cancelled', 'no_show']
        for i in range(20):
            Appointment.objects.create(
                doctor=random.choice(doctors), patient=random.choice(patients),
                date=today + timedelta(days=random.randint(-5, 10)),
                time=time(random.randint(8, 16), random.choice([0, 30])),
                status=random.choice(statuses), reason=random.choice(['Checkup', 'Follow-up', 'Consultation', 'Emergency', 'Lab Results']),
                no_show_risk=round(random.uniform(0.05, 0.6), 2)
            )

    def _seed_inventory(self, users):
        if Warehouse.objects.exists():
            self.stdout.write('  Inventory already seeded, skipping.')
            return
        self.stdout.write('  Seeding Inventory...')
        wh1 = Warehouse.objects.create(name='Main Warehouse', location='Building A, Floor 1', capacity=50000)
        wh2 = Warehouse.objects.create(name='Overflow Storage', location='Building C', capacity=20000)

        categories = ['Electronics', 'Office Supplies', 'Network Equipment', 'Security Hardware', 'Servers', 'Cables']
        products = []
        for i in range(25):
            cat = random.choice(categories)
            p = Product.objects.create(
                sku=f'SKU-{uuid.uuid4().hex[:8].upper()}', name=f'{cat} Item {i+1}',
                category=cat, unit_price=round(random.uniform(5, 500), 2), cost_price=round(random.uniform(3, 400), 2),
                quantity=random.randint(0, 200), reorder_level=random.randint(5, 30),
                warehouse=random.choice([wh1, wh2])
            )
            products.append(p)

        for name in ['TechSupply Co', 'NetGear Distributors', 'SecureHW Inc', 'CableWorld']:
            s = Supplier.objects.create(name=name, email=f'sales@{name.lower().replace(" ", "")}.com', rating=round(random.uniform(2.5, 5), 1), on_time_delivery_pct=round(random.uniform(75, 99), 1))
            s.products.add(*random.sample(products, min(8, len(products))))

        sensors_data = [
            ('Temp Sensor A1', 'temperature', wh1, 'Aisle 1', 22.5, 'C', 15, 35),
            ('Humidity A2', 'humidity', wh1, 'Aisle 2', 55.0, '%', 30, 70),
            ('Weight Scale B1', 'weight', wh1, 'Loading Dock', 450, 'kg', None, 1000),
            ('Motion Detector C1', 'motion', wh2, 'Entrance', 0, 'events', None, None),
            ('RFID Gate Main', 'rfid', wh1, 'Main Gate', 1234, 'scans', None, None),
            ('Temp Sensor C2', 'temperature', wh2, 'Cold Storage', 4.2, 'C', 0, 8),
        ]
        for name, stype, wh, loc, val, unit, tmin, tmax in sensors_data:
            IoTSensor.objects.create(name=name, sensor_type=stype, warehouse=wh, location_detail=loc, current_value=val, unit=unit, threshold_min=tmin, threshold_max=tmax)

    def _seed_payments(self, users):
        if Wallet.objects.exists():
            self.stdout.write('  Payments already seeded, skipping.')
            return
        self.stdout.write('  Seeding Payments...')
        wallets = []
        names = ['Alice Johnson', 'Bob Smith', 'Carol Davis', 'David Lee', 'Enterprise Corp', 'Merchant XYZ']
        types = ['personal', 'personal', 'personal', 'personal', 'business', 'business']
        for i, (name, wtype) in enumerate(zip(names, types)):
            w = Wallet.objects.create(
                owner=users[i] if i < len(users) else None, owner_name=name,
                wallet_type=wtype, balance=round(random.uniform(500, 25000), 2),
                is_verified=random.choice([True, True, False])
            )
            wallets.append(w)

        tx_types = ['deposit', 'withdrawal', 'transfer', 'payment', 'refund']
        for i in range(30):
            s = random.choice(wallets)
            r = random.choice([w for w in wallets if w != s])
            amt = round(random.uniform(10, 3000), 2)
            fee = round(amt * 0.015, 2)
            risk = round(random.uniform(0, 0.5), 2)
            txn = Transaction.objects.create(
                idempotency_key=uuid.uuid4().hex, sender=s, receiver=r,
                transaction_type=random.choice(tx_types), amount=amt, fee=fee,
                status=random.choices(['completed', 'pending', 'failed'], weights=[80, 15, 5])[0],
                description=f'Transaction #{i+1}', risk_score=risk
            )
            if risk > 0.35:
                FraudAlert.objects.create(transaction=txn, reason=random.choice(['Unusual amount', 'New device', 'Velocity check failed', 'Geographic anomaly']), risk_score=risk)

    def _seed_training(self, users):
        if Course.objects.exists():
            self.stdout.write('  Training already seeded, skipping.')
            return
        self.stdout.write('  Seeding Training...')
        courses_data = [
            ('Cybersecurity Fundamentals', 'Security', 8, 299),
            ('Ethical Hacking & Pentesting', 'Security', 12, 499),
            ('Cloud Architecture (AWS/Azure)', 'Cloud', 10, 399),
            ('Python for Data Science', 'Programming', 6, 199),
            ('DevOps & CI/CD Pipelines', 'DevOps', 8, 349),
            ('Machine Learning Essentials', 'AI/ML', 10, 449),
        ]
        for title, cat, weeks, price in courses_data:
            c = Course.objects.create(title=title, description=f'Comprehensive {title} course with hands-on projects.',
                                       instructor=users[0], category=cat, duration_weeks=weeks, price=price)
            for u in random.sample(users[1:], min(3, len(users)-1)):
                Enrollment.objects.create(student=u, course=c, progress=round(random.uniform(10, 95), 1))

            Quiz.objects.create(
                course=c, title=f'{title} Final Assessment',
                questions=[
                    {'question': f'What is a key concept in {cat}?', 'options': ['Option A', 'Option B', 'Option C', 'Option D'], 'answer': 'Option A'},
                    {'question': f'Which tool is used in {cat}?', 'options': ['Tool X', 'Tool Y', 'Tool Z', 'Tool W'], 'answer': 'Tool Y'},
                    {'question': f'Best practice for {cat}?', 'options': ['Practice 1', 'Practice 2', 'Practice 3', 'Practice 4'], 'answer': 'Practice 2'},
                ],
                time_limit_minutes=20, pass_score=60
            )

    def _seed_jobs(self, users):
        if Company.objects.exists():
            self.stdout.write('  Jobs already seeded, skipping.')
            return
        self.stdout.write('  Seeding Jobs...')
        companies_data = [
            ('TechCorp', 'Technology', 'San Francisco, CA', '1000-5000'),
            ('SecureNet', 'Cybersecurity', 'Austin, TX', '100-500'),
            ('DataFlow Inc', 'Data Analytics', 'New York, NY', '500-1000'),
            ('CloudNine', 'Cloud Computing', 'Seattle, WA', '200-500'),
        ]
        companies = []
        for name, ind, loc, size in companies_data:
            c = Company.objects.create(name=name, industry=ind, location=loc, size=size, description=f'{name} is a leading {ind} company.', rating=round(random.uniform(3.5, 5), 1))
            companies.append(c)

        jobs_data = [
            ('Senior Security Engineer', ['Python', 'SIEM', 'Pentesting', 'AWS'], 'full_time', 120000, 180000),
            ('Full Stack Developer', ['React', 'Django', 'PostgreSQL', 'Docker'], 'full_time', 100000, 150000),
            ('Data Scientist', ['Python', 'TensorFlow', 'SQL', 'Statistics'], 'full_time', 110000, 160000),
            ('DevOps Engineer', ['Kubernetes', 'Terraform', 'CI/CD', 'Linux'], 'full_time', 115000, 170000),
            ('Cloud Architect', ['AWS', 'Azure', 'GCP', 'IaC'], 'contract', 140000, 200000),
            ('Penetration Tester', ['Burp Suite', 'Metasploit', 'Nmap', 'Python'], 'full_time', 95000, 140000),
            ('ML Engineer Intern', ['Python', 'PyTorch', 'NLP'], 'internship', 40000, 60000),
            ('Frontend Developer', ['React', 'TypeScript', 'TailwindCSS'], 'part_time', 50000, 80000),
        ]
        for title, skills, jtype, smin, smax in jobs_data:
            JobListing.objects.create(
                company=random.choice(companies), title=title, description=f'We are looking for a {title} to join our team.',
                requirements=f'3+ years of experience with {", ".join(skills[:2])}.',
                skills=skills, job_type=jtype, location=random.choice(companies).location,
                is_remote=random.choice([True, False]), salary_min=smin, salary_max=smax
            )

        for u in users[1:4]:
            Resume.objects.create(
                user=u, full_name=f'{u.first_name} {u.last_name}', headline='Software Engineer',
                summary='Experienced developer with a passion for technology.',
                skills=['Python', 'Django', 'React', 'PostgreSQL', 'Docker'],
                experience=[{'title': 'Developer', 'company': 'Acme Corp', 'duration': '2 years', 'description': 'Full stack development'}],
                education=[{'degree': 'BSc Computer Science', 'institution': 'Tech University', 'year': '2020'}]
            )

    def _seed_pbx(self, users):
        if Extension.objects.exists():
            self.stdout.write('  PBX already seeded, skipping.')
            return
        self.stdout.write('  Seeding PBX...')
        extensions = []
        depts = ['Sales', 'Support', 'Engineering', 'HR', 'Finance']
        for i in range(12):
            ext = Extension.objects.create(
                number=str(100 + i), name=f'Ext {100+i} - {depts[i % len(depts)]}',
                department=depts[i % len(depts)], type='user',
                status=random.choice(['online', 'online', 'online', 'offline', 'busy']),
                assigned_to=users[i % len(users)]
            )
            extensions.append(ext)

        IVRMenu.objects.create(name='Main Menu', greeting_text='Welcome to Enterprise Corp. Press 1 for Sales, 2 for Support, 3 for Billing.',
                               options=[{'key': '1', 'label': 'Sales', 'action': 'transfer', 'target': '100'},
                                        {'key': '2', 'label': 'Support', 'action': 'transfer', 'target': '101'},
                                        {'key': '3', 'label': 'Billing', 'action': 'transfer', 'target': '104'}])

        callers = ['+1-555-1234', '+1-555-5678', '+1-555-9012', '+44-20-7946-0958', '+61-2-1234-5678']
        sentiments = ['positive', 'neutral', 'negative', 'frustrated', '']
        for i in range(40):
            dur = random.randint(5, 600)
            CallLog.objects.create(
                caller=random.choice(callers), callee=random.choice(extensions).number,
                extension=random.choice(extensions),
                direction=random.choice(['inbound', 'inbound', 'outbound', 'internal']),
                status=random.choices(['answered', 'missed', 'voicemail', 'busy'], weights=[60, 20, 10, 10])[0],
                duration_seconds=dur, sentiment=random.choice(sentiments),
                cost=round(dur * 0.002, 4)
            )

    def _seed_attendance(self):
        if Employee.objects.exists():
            self.stdout.write('  Attendance already seeded, skipping.')
            return
        self.stdout.write('  Seeding Attendance...')
        depts = ['Engineering', 'Security', 'HR', 'Finance', 'Operations', 'IT']
        positions = ['Analyst', 'Manager', 'Senior Engineer', 'Specialist', 'Director', 'Technician']
        employees = []
        for i in range(15):
            e = Employee.objects.create(
                employee_id=f'EMP-{1000+i}', name=f'Employee {chr(65+i)} {chr(75+i)}son',
                department=depts[i % len(depts)], position=positions[i % len(positions)],
                shift=random.choice(['morning', 'afternoon', 'flexible']),
                is_enrolled=True, is_active=True
            )
            employees.append(e)

        for loc in [('Main Entrance', 'entrance'), ('Building B Exit', 'exit'), ('Lobby Cam', 'hallway'), ('Server Room', 'entrance')]:
            Camera.objects.create(name=f'CAM-{loc[0][:4].upper()}', location=loc[0], camera_type=loc[1], rtsp_url=f'rtsp://192.168.1.{random.randint(10,50)}:554/stream')

        today = date.today()
        for day_offset in range(-7, 1):
            d = today + timedelta(days=day_offset)
            for emp in employees:
                if random.random() < 0.1:
                    AttendanceRecord.objects.create(employee=emp, date=d, status='absent')
                elif random.random() < 0.05:
                    AttendanceRecord.objects.create(employee=emp, date=d, status='leave')
                else:
                    hour = random.randint(7, 9)
                    minute = random.randint(0, 59)
                    ci = timezone.now().replace(hour=hour, minute=minute, second=0) - timedelta(days=-day_offset)
                    co = ci + timedelta(hours=random.randint(7, 10), minutes=random.randint(0, 59))
                    status = 'late' if hour >= 9 else 'present'
                    ot = max(0, round((co - ci).total_seconds() / 3600 - 8, 2))
                    try:
                        AttendanceRecord.objects.create(
                            employee=emp, date=d, check_in=ci, check_out=co, status=status,
                            confidence_score=round(random.uniform(0.88, 0.99), 2), overtime_hours=ot
                        )
                    except Exception:
                        pass
