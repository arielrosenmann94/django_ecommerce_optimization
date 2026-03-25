import random
import uuid
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.utils import timezone
from faker import Faker

from apps.users.models import CustomUser, CustomerProfile
from apps.catalogue.models import Category, Brand, Product
from apps.orders.models import Order, OrderItem
from apps.payments.models import Transaction
from apps.reviews.models import ProductReview


class Command(BaseCommand):
    help = 'Seed the database with massive amounts of data for optimization practice'

    def handle(self, *args, **kwargs):
        fake = Faker('es_CL')

        self.stdout.write('🗑️  Limpiando datos anteriores...')
        ProductReview.objects.all().delete()
        Transaction.objects.all().delete()
        OrderItem.objects.all().delete()
        Order.objects.all().delete()
        Product.objects.all().delete()
        Brand.objects.all().delete()
        Category.objects.all().delete()
        CustomerProfile.objects.all().delete()
        CustomUser.objects.filter(is_superuser=False).delete()

        # --- CATEGORIES (100) ---
        self.stdout.write('📁 Creando Categorías...')
        cat_names = set()
        while len(cat_names) < 100:
            cat_names.add(fake.unique.word().capitalize())
        categories = [Category(name=n, slug=n.lower().replace(' ', '-'), description=fake.text(500)) for n in cat_names]
        Category.objects.bulk_create(categories)
        categories = list(Category.objects.all())
        fake.unique.clear()

        # --- BRANDS (150) ---
        self.stdout.write('🏷️  Creando Marcas...')
        brand_names = set()
        while len(brand_names) < 150:
            brand_names.add(fake.unique.company())
        brands = [Brand(name=n, description=fake.text(300)) for n in brand_names]
        Brand.objects.bulk_create(brands)
        brands = list(Brand.objects.all())
        fake.unique.clear()

        # --- PRODUCTS (50,000) ---
        self.stdout.write('📦 Creando 50.000 Productos (esto toma un momento)...')
        products = []
        for i in range(50000):
            products.append(Product(
                category=random.choice(categories),
                brand=random.choice(brands),
                name=fake.catch_phrase(),
                sku=uuid.uuid4().hex[:12],
                price=Decimal(str(round(random.uniform(5.0, 2000.0), 2))),
                compare_at_price=Decimal(str(round(random.uniform(10.0, 2500.0), 2))),
                description=fake.text(max_nb_chars=1500),
                specifications={'weight': f'{random.uniform(0.1, 50.0):.1f}kg', 'color': fake.color_name()},
                stock=random.randint(0, 500),
                is_active=random.choice([True, True, True, False]),
            ))
            if len(products) >= 5000:
                Product.objects.bulk_create(products)
                products = []
        if products:
            Product.objects.bulk_create(products)
        product_ids = list(Product.objects.values_list('id', flat=True))

        # --- CUSTOMERS (100,000 users) ---
        self.stdout.write('👤 Creando 100.000 Clientes...')
        users = []
        for i in range(100000):
            users.append(CustomUser(
                username=f'user_{i}_{uuid.uuid4().hex[:6]}',
                email=f'user_{i}_{uuid.uuid4().hex[:4]}@example.com',
                first_name=fake.first_name(),
                last_name=fake.last_name(),
                phone=fake.phone_number(),
            ))
            if len(users) >= 5000:
                CustomUser.objects.bulk_create(users)
                users = []
        if users:
            CustomUser.objects.bulk_create(users)
        user_ids = list(CustomUser.objects.filter(is_superuser=False).values_list('id', flat=True))

        self.stdout.write('👤 Creando perfiles de cliente...')
        profiles = []
        for uid in user_ids:
            profiles.append(CustomerProfile(
                user_id=uid,
                city=fake.city(),
                country='Chile',
                address=fake.street_address(),
                bio=fake.text(200),
                loyalty_points=random.randint(0, 10000),
            ))
            if len(profiles) >= 5000:
                CustomerProfile.objects.bulk_create(profiles)
                profiles = []
        if profiles:
            CustomerProfile.objects.bulk_create(profiles)

        # --- ORDERS (500,000) ---
        self.stdout.write('🛒 Creando 500.000 Pedidos (esto tardará varios minutos)...')
        statuses = ['pending', 'confirmed', 'shipped', 'delivered', 'cancelled']
        orders = []
        for i in range(500000):
            orders.append(Order(
                customer_id=random.choice(user_ids),
                status=random.choice(statuses),
                total_amount=Decimal('0.00'),
                shipping_address=fake.address(),
            ))
            if len(orders) >= 10000:
                Order.objects.bulk_create(orders)
                orders = []
        if orders:
            Order.objects.bulk_create(orders)
        order_ids = list(Order.objects.values_list('id', flat=True))

        # --- ORDER ITEMS (~1,500,000) ---
        self.stdout.write('📋 Creando ~1.500.000 Items de Pedido...')
        items = []
        for oid in order_ids:
            for _ in range(random.randint(1, 4)):
                pid = random.choice(product_ids)
                items.append(OrderItem(
                    order_id=oid,
                    product_id=pid,
                    quantity=random.randint(1, 5),
                    unit_price=Decimal(str(round(random.uniform(5.0, 2000.0), 2))),
                ))
            if len(items) >= 10000:
                OrderItem.objects.bulk_create(items)
                items = []
        if items:
            OrderItem.objects.bulk_create(items)

        # --- TRANSACTIONS (500,000) ---
        self.stdout.write('💳 Creando 500.000 Transacciones...')
        methods = ['credit_card', 'debit_card', 'paypal', 'transfer']
        txn_statuses = ['pending', 'completed', 'completed', 'completed', 'failed', 'refunded']
        txns = []
        for oid in order_ids:
            txns.append(Transaction(
                order_id=oid,
                customer_id=random.choice(user_ids),
                amount=Decimal(str(round(random.uniform(10.0, 5000.0), 2))),
                method=random.choice(methods),
                status=random.choice(txn_statuses),
                transaction_id=uuid.uuid4().hex,
            ))
            if len(txns) >= 10000:
                Transaction.objects.bulk_create(txns)
                txns = []
        if txns:
            Transaction.objects.bulk_create(txns)

        # --- REVIEWS (100,000) ---
        self.stdout.write('⭐ Creando 100.000 Reseñas...')
        reviews = []
        for _ in range(100000):
            reviews.append(ProductReview(
                product_id=random.choice(product_ids),
                customer_id=random.choice(user_ids),
                rating=random.randint(1, 5),
                title=fake.sentence(nb_words=5),
                comment=fake.text(300),
                is_verified=random.choice([True, False]),
            ))
            if len(reviews) >= 5000:
                ProductReview.objects.bulk_create(reviews)
                reviews = []
        if reviews:
            ProductReview.objects.bulk_create(reviews)

        self.stdout.write(self.style.SUCCESS(
            '✅ ¡Base de datos poblada exitosamente!\n'
            f'   Categorías: 100\n'
            f'   Marcas: 150\n'
            f'   Productos: 50.000\n'
            f'   Clientes: 100.000\n'
            f'   Pedidos: 500.000\n'
            f'   Items: ~1.500.000\n'
            f'   Transacciones: 500.000\n'
            f'   Reseñas: 100.000'
        ))
