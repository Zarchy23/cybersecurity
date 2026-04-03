"""
Management command to seed realistic Inventory data
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
import random

from systems.models import Warehouse, Product, Supplier, StockMovement, IoTSensor


class Command(BaseCommand):
    help = 'Seeds realistic Inventory management data'

    def handle(self, *args, **options):
        self.stdout.write("📦 Seeding Inventory Data...")
        
        products_data = [
            {'name': 'Laptop', 'sku': 'LAP001', 'category': 'Electronics'},
            {'name': 'Mouse', 'sku': 'MOU001', 'category': 'Peripherals'},
            {'name': 'Keyboard', 'sku': 'KEY001', 'category': 'Peripherals'},
            {'name': 'Monitor', 'sku': 'MON001', 'category': 'Electronics'},
            {'name': 'USB Cable', 'sku': 'USB001', 'category': 'Cables'},
            {'name': 'HDMI Cable', 'sku': 'HDM001', 'category': 'Cables'},
            {'name': 'Desk', 'sku': 'DSK001', 'category': 'Furniture'},
            {'name': 'Chair', 'sku': 'CHR001', 'category': 'Furniture'},
        ]
        
        # Create warehouses
        warehouses = []
        for i in range(3):
            warehouse, _ = Warehouse.objects.get_or_create(
                name=f'Warehouse {chr(65+i)}',
                defaults={'location': f'Location {i+1}', 'capacity': 10000}
            )
            warehouses.append(warehouse)
        
        # Create suppliers
        suppliers = []
        for i in range(5):
            supplier, _ = Supplier.objects.get_or_create(
                name=f'Supplier {i+1}',
                defaults={'email': f'supplier{i}@company.local', 'phone': f'555-200{i}'}
            )
            suppliers.append(supplier)
        
        # Create products
        products = []
        for product_data in products_data:
            product, _ = Product.objects.get_or_create(
                sku=product_data['sku'],
                defaults={
                    'name': product_data['name'],
                    'category': product_data['category'],
                    'unit_price': round(random.uniform(10, 1000), 2),
                    'cost_price': round(random.uniform(5, 500), 2),
                    'quantity': random.randint(50, 500),
                    'reorder_level': 50,
                    'warehouse': random.choice(warehouses),
                }
            )
            products.append(product)
        
        # Create stock movements
        movement_count = 0
        for _ in range(20):
            StockMovement.objects.create(
                product=random.choice(products),
                movement_type=random.choice(['in', 'out', 'transfer', 'adjustment']),
                quantity=random.randint(1, 100),
                reference=f'REF{random.randint(100000, 999999)}',
                notes=random.choice(['Sale', 'Purchase', 'Inventory Adjustment', 'Damage'])
            )
            movement_count += 1
        
        # Create IoT sensors
        sensor_count = 0
        for warehouse in warehouses:
            for _ in range(2):
                IoTSensor.objects.create(
                    name=f'Sensor {warehouse.name} {sensor_count}',
                    sensor_type=random.choice(['temperature', 'humidity', 'motion']),
                    warehouse=warehouse,
                    current_value=round(random.uniform(15, 35), 1) if random.random() > 0.5 else round(random.uniform(30, 90), 1),
                    unit='C' if random.random() > 0.5 else '%',
                )
                sensor_count += 1
        
        self.stdout.write(self.style.SUCCESS(
            f'✅ Created {len(warehouses)} warehouses, {len(products)} products, '
            f'{len(suppliers)} suppliers, {movement_count} stock movements, and {sensor_count} IoT sensors'
        ))