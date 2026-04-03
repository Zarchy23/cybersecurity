"""
Management command to seed realistic Payment data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
import random
import uuid

from systems.models import Wallet, Transaction, FraudAlert


class Command(BaseCommand):
    help = 'Seeds realistic Payment and Wallet data'

    def handle(self, *args, **options):
        self.stdout.write("💳 Seeding Payment Data...")
        
        users = User.objects.all()[:10]
        if not users:
            self.stdout.write(self.style.WARNING('No users found!'))
            return
        
        # Create wallets
        wallets = []
        for user in users:
            wallet, _ = Wallet.objects.get_or_create(
                owner=user,
                defaults={
                    'owner_name': user.get_full_name() or user.username,
                    'wallet_type': random.choice(['personal', 'business', 'savings']),
                    'balance': round(random.uniform(100, 5000), 2),
                    'currency': 'USD',
                    'is_active': True,
                }
            )
            wallets.append(wallet)
        
        # Create transactions
        transaction_count = 0
        for _ in range(50):
            sender = random.choice(wallets)
            receiver = random.choice(wallets)
            
            if sender != receiver:
                Transaction.objects.create(
                    idempotency_key=str(uuid.uuid4()),
                    sender=sender,
                    receiver=receiver,
                    amount=round(random.uniform(10, 500), 2),
                    transaction_type=random.choice(['transfer', 'payment', 'deposit']),
                    status=random.choice(['pending', 'completed', 'failed']),
                    description=random.choice(['Payment', 'Transfer', 'Refund'])
                )
                transaction_count += 1
        
        # Create fraud alerts (10% of transactions)
        fraud_count = 0
        for transaction in Transaction.objects.all()[:5]:
            FraudAlert.objects.create(
                transaction=transaction,
                risk_score=random.uniform(70, 100),
                reason=random.choice(['Unusual amount', 'High velocity', 'New device'])
            )
            fraud_count += 1
        
        self.stdout.write(self.style.SUCCESS(
            f'✅ Created {len(wallets)} wallets, {transaction_count} transactions, '
            f'and {fraud_count} fraud alerts'
        ))