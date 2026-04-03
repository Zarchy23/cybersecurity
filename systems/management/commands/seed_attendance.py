"""
Management command to seed realistic Attendance/Face Recognition data
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta, time, datetime
import random

from systems.models import Employee, AttendanceRecord, Camera


class Command(BaseCommand):
    help = 'Seeds realistic Attendance tracking data'

    def handle(self, *args, **options):
        self.stdout.write("👥 Seeding Attendance Data...")
        
        # Create employees
        employees = []
        departments = ['Sales', 'Engineering', 'HR', 'Finance', 'Operations']
        employee_names = ['Alice', 'Bob', 'Carol', 'David', 'Emma', 'Frank', 'Grace', 'Henry', 'Iris', 'Jack',
                         'Kevin', 'Laura', 'Michael', 'Nancy', 'Oliver', 'Patricia', 'Quinn', 'Robert', 'Sandra', 'Thomas']
        
        for i in range(20):
            employee, _ = Employee.objects.get_or_create(
                employee_id=f'EMP{i:05d}',
                defaults={
                    'name': employee_names[i],
                    'department': random.choice(departments),
                    'position': random.choice(['Manager', 'Developer', 'Analyst', 'Specialist']),
                    'shift': random.choice(['morning', 'afternoon', 'flexible']),
                    'is_enrolled': random.choice([True, False]),
                    'is_active': True,
                }
            )
            employees.append(employee)
        
        # Create cameras
        cameras = []
        locations = ['Main Entrance', 'Side Entrance', 'Back Exit']
        for i, location in enumerate(locations):
            camera, _ = Camera.objects.get_or_create(
                name=f'Camera {i+1}',
                defaults={
                    'location': location,
                    'camera_type': random.choice(['entrance', 'exit', 'hallway']),
                    'is_online': True,
                }
            )
            cameras.append(camera)
        
        # Create attendance records
        attendance_count = 0
        now = timezone.now()
        
        for employee in employees:
            for days_back in range(30):
                # 85% attendance rate
                if random.random() < 0.85:
                    day_date = (now.date() - timedelta(days=days_back))
                    
                    # Morning check-in (8-9 AM)
                    check_in_hour = 8
                    check_in_minute = random.randint(0, 59)
                    check_in_time = timezone.make_aware(
                        datetime.combine(day_date, time(hour=check_in_hour, minute=check_in_minute))
                    )
                    
                    # Evening check-out (5-6 PM)
                    check_out_hour = 17
                    check_out_minute = random.randint(0, 59)
                    check_out_time = timezone.make_aware(
                        datetime.combine(day_date, time(hour=check_out_hour, minute=check_out_minute))
                    )
                    
                    AttendanceRecord.objects.create(
                        employee=employee,
                        date=day_date,
                        check_in=check_in_time,
                        check_out=check_out_time,
                        status=random.choice(['present', 'late']) if random.random() > 0.1 else 'absent',
                        confidence_score=round(random.uniform(0.85, 0.99), 2),
                        camera_id=random.choice([c.name for c in cameras]),
                    )
                    attendance_count += 1
        
        self.stdout.write(self.style.SUCCESS(
            f'✅ Created {len(employees)} employees, {len(cameras)} cameras, '
            f'and {attendance_count} attendance records'
        ))