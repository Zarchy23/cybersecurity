"""
Management command to seed realistic Chatbot data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
import random
import uuid

from chatbot.models import ChatSession, Message


class Command(BaseCommand):
    help = 'Seeds realistic Chatbot conversation data'

    def handle(self, *args, **options):
        self.stdout.write("🤖 Seeding Chatbot Data...")
        
        users = list(User.objects.all()[:10])
        if not users:
            self.stdout.write(self.style.WARNING('No users found!'))
            return
        
        session_count = 0
        message_count = 0
        
        sample_questions = [
            'How do I reset my password?',
            'Can you help me troubleshoot my issue?',
            'What are your business hours?',
            'How do I create an account?',
            'What is your refund policy?',
        ]
        
        for user in users:
            for _ in range(random.randint(2, 5)):
                session = ChatSession.objects.create(
                    user=user,
                    session_id=str(uuid.uuid4()),
                )
                session_count += 1
                
                # Create messages in session
                for msg_idx in range(random.randint(3, 15)):
                    Message.objects.create(
                        session=session,
                        message_type='user' if msg_idx % 2 == 0 else 'bot',
                        content=random.choice(sample_questions),
                    )
                    message_count += 1
        
        self.stdout.write(self.style.SUCCESS(
            f'✅ Created {session_count} chat sessions and {message_count} messages'
        ))
