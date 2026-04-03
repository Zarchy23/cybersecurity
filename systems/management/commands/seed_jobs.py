"""
Management command to seed realistic Jobs Platform data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
import random

from systems.models import Company, JobListing, Resume, JobApplication


class Command(BaseCommand):
    help = 'Seeds realistic Job Platform data'

    def handle(self, *args, **options):
        self.stdout.write("💼 Seeding Jobs Platform Data...")
        
        job_titles = [
            'Python Developer', 'Full Stack Engineer', 'DevOps Engineer',
            'Security Analyst', 'Cloud Architect', 'Database Administrator',
            'Frontend Developer', 'Mobile Developer', 'Data Scientist',
        ]
        
        # Create companies
        companies = []
        for i in range(5):
            company, _ = Company.objects.get_or_create(
                name=f'Company {i+1}',
                defaults={
                    'industry': random.choice(['Tech', 'Finance', 'Healthcare', 'Retail']),
                    'description': f'A company in {random.choice(["Tech", "Finance", "Healthcare", "Retail"])} sector',
                    'website': f'https://company{i}.local',
                    'location': f'City {i+1}',
                    'size': random.choice(['10-50', '50-200', '200-1000', '1000+']),
                    'rating': round(random.uniform(3, 5), 1)
                }
            )
            companies.append(company)
        
        # Create job listings
        job_count = 0
        for company in companies:
            for _ in range(3):
                JobListing.objects.create(
                    company=company,
                    title=random.choice(job_titles),
                    description='Job description here',
                    requirements='Requirements here',
                    job_type=random.choice(['full_time', 'part_time', 'contract']),
                    location=f'City {random.randint(1, 5)}',
                    is_remote=random.choice([True, False]),
                    salary_min=random.randint(50000, 80000),
                    salary_max=random.randint(100000, 200000),
                    status='open',
                )
                job_count += 1
        
        users = User.objects.all()[:10]
        if not users:
            return
        
        # Create resumes
        resumes = []
        for user in users:
            resume, _ = Resume.objects.get_or_create(
                user=user,
                defaults={
                    'full_name': user.get_full_name() or user.username,
                    'headline': f'Professional {random.choice(job_titles)}',
                    'summary': 'Professional summary here',
                    'skills': random.sample(['Python', 'Java', 'JavaScript', 'AWS', 'Docker', 'Kubernetes'], 3),
                }
            )
            resumes.append(resume)
        
        # Create applications
        app_count = 0
        for job in JobListing.objects.all()[:10]:
            users_list = list(users)
            if users_list:
                for user in random.sample(users_list, min(random.randint(1, 4), len(users_list))):
                    try:
                        JobApplication.objects.create(
                            applicant=user,
                            job=job,
                            resume=Resume.objects.filter(user=user).first(),
                            status=random.choice(['applied', 'screening', 'interview', 'rejected', 'offered']),
                            cover_letter='Cover letter content here',
                        )
                        app_count += 1
                    except:
                        pass
        
        self.stdout.write(self.style.SUCCESS(
            f'✅ Created {len(companies)} companies, {job_count} job listings, '
            f'{len(resumes)} resumes, and {app_count} applications'
        ))