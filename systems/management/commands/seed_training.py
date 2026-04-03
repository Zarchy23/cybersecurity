"""
Management command to seed realistic Training data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
import random
import hashlib

from systems.models import Course, Enrollment, Quiz, QuizAttempt, Certificate


class Command(BaseCommand):
    help = 'Seeds realistic Training and Learning Management data'

    def handle(self, *args, **options):
        self.stdout.write("🎓 Seeding Training Data...")
        
        courses_data = [
            {'title': 'Python for Beginners', 'category': 'Programming'},
            {'title': 'Web Development Fundamentals', 'category': 'Programming'},
            {'title': 'Advanced Django', 'category': 'Programming'},
            {'title': 'Docker & Kubernetes', 'category': 'DevOps'},
            {'title': 'Cloud Security', 'category': 'Security'},
            {'title': 'Database Design', 'category': 'Databases'},
        ]
        
        # Create courses
        courses = []
        for course_data in courses_data:
            course, _ = Course.objects.get_or_create(
                title=course_data['title'],
                defaults={
                    'description': f'Description for {course_data["title"]}',
                    'category': course_data['category'],
                    'duration_weeks': random.randint(4, 16),
                    'price': random.choice([0, 50, 100, 200]),
                    'max_students': 30,
                    'is_active': True,
                }
            )
            courses.append(course)
        
        users = list(User.objects.all()[:10])
        if not users:
            self.stdout.write(self.style.WARNING('No users found!'))
            return
        
        # Create enrollments
        enrollment_count = 0
        for user in users:
            for course in random.sample(courses, random.randint(1, min(4, len(courses)))):
                enrollment, _ = Enrollment.objects.get_or_create(
                    student=user,
                    course=course,
                    defaults={
                        'progress': random.randint(0, 100),
                        'status': random.choice(['active', 'completed', 'dropped']),
                    }
                )
                enrollment_count += 1
        
        # Create quizzes
        quiz_count = 0
        for course in courses:
            for i in range(2):
                quiz, _ = Quiz.objects.get_or_create(
                    course=course,
                    title=f'{course.title} Quiz {i+1}',
                    defaults={
                        'questions': [{'question': f'Question {j}', 'options': ['A', 'B', 'C', 'D'], 'answer': 'A'} for j in range(1, 11)],
                        'time_limit_minutes': 30,
                        'pass_score': 70,
                        'is_active': True,
                    }
                )
                quiz_count += 1
        
        # Create quiz attempts
        quiz_attempt_count = 0
        for quiz in list(Quiz.objects.all())[:5]:
            for user in random.sample(users, min(3, len(users))):
                QuizAttempt.objects.create(
                    student=user,
                    quiz=quiz,
                    answers=[],
                    score=random.randint(40, 100),
                    passed=random.random() < 0.7,
                )
                quiz_attempt_count += 1
        
        # Create certificates
        cert_count = 0
        for enrollment in Enrollment.objects.filter(status='completed')[:5]:
            Certificate.objects.get_or_create(
                student=enrollment.student,
                course=enrollment.course,
                defaults={
                    'grade': random.choice(['A', 'B', 'C']),
                    'verification_hash': hashlib.sha256(f'{enrollment.student.id}{enrollment.course.id}'.encode()).hexdigest(),
                }
            )
            cert_count += 1
        
        self.stdout.write(self.style.SUCCESS(
            f'✅ Created {len(courses)} courses, {enrollment_count} enrollments, '
            f'{quiz_count} quizzes, {quiz_attempt_count} attempts, and {cert_count} certificates'
        ))
