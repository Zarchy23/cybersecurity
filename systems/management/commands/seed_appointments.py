"""
Management command to seed realistic Appointment data
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta, time
import random

from systems.models import Doctor, Patient, Appointment


class Command(BaseCommand):
    help = 'Seeds realistic Appointment scheduling data'

    def handle(self, *args, **options):
        self.stdout.write("🏥 Seeding Appointment Data...")
        
        # Create doctors
        doctors = []
        specializations = ['Cardiology', 'Dermatology', 'Neurology', 'Orthopedics', 'Pediatrics', 'Psychiatry']
        doctor_names = ['Alice Johnson', 'Bob Smith', 'Carol White', 'David Brown', 'Emma Davis', 'Frank Miller']
        
        for i in range(6):
            doctor, _ = Doctor.objects.get_or_create(
                name=doctor_names[i],
                defaults={
                    'specialization': specializations[i],
                    'email': f'dr{i}@hospital.local',
                    'phone': f'555-100{i}',
                    'available_days': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'],
                }
            )
            doctors.append(doctor)
        
        # Create patients
        patients = []
        patient_names = ['John Adams', 'Mary Baker', 'Charles Clark', 'Diana Davis', 'Edward Evans', 
                        'Fiona Foster', 'George Gray', 'Hannah Hill', 'Isaac Irving', 'Julia Jones',
                        'Kevin King', 'Laura Lewis', 'Michael Martin', 'Nancy Nelson', 'Oliver Owen']
        
        for i in range(15):
            patient, _ = Patient.objects.get_or_create(
                name=patient_names[i],
                defaults={
                    'email': f'patient{i}@example.local',
                    'phone': f'555-200{i%10}',
                    'date_of_birth': timezone.now().date() - timedelta(days=random.randint(20*365, 80*365)),
                    'insurance_provider': random.choice(['BlueShield', 'Aetna', 'Cigna', 'UnitedHealth']),
                    'insurance_number': f'INS{i:06d}',
                }
            )
            patients.append(patient)
        
        # Create appointments
        appointments_count = 0
        now = timezone.now()
        for _ in range(30):
            appointment_date = (now + timedelta(days=random.randint(1, 30))).date()
            appointment_hour = random.randint(9, 16)
            appointment_minute = random.choice([0, 30])
            appointment_time = time(hour=appointment_hour, minute=appointment_minute)
            
            Appointment.objects.create(
                doctor=random.choice(doctors),
                patient=random.choice(patients),
                date=appointment_date,
                time=appointment_time,
                reason=random.choice(['Checkup', 'Follow-up', 'Consultation', 'Treatment']),
                status=random.choice(['scheduled', 'completed', 'cancelled']),
            )
            appointments_count += 1
        
        self.stdout.write(self.style.SUCCESS(
            f'✅ Created {len(doctors)} doctors, {len(patients)} patients, '
            f'and {appointments_count} appointments'
        ))
