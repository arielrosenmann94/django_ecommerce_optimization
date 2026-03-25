from django.shortcuts import render
from apps.orders.models import Order, OrderItem
from apps.payments.models import Transaction
from apps.users.models import CustomUser, CustomerProfile


def dashboard(request):
    """
    🔴 BUG #3 - AVANZADO CRÍTICO: Carga 500k+ registros en memoria
    🟡 BUG #4 - INTERMEDIO: Agregación en Python en vez de aggregate()
    🔴 BUG #5 - AVANZADO: sorted() en Python en vez de .order_by()
    🟢 BUG #1 - NOVATO: N+1 al acceder a customer en recent_orders
    """
    # 🔴 BUG CRÍTICO: Carga TODOS los 500k pedidos en memoria
    all_orders = list(Order.objects.all())

    # 🟢 BUG: len() en vez de .count()
    total_orders = len(all_orders)

    # 🟡 BUG: Suma en Python en vez de aggregate(Sum('total_amount'))
    total_revenue = 0
    for order in all_orders:
        total_revenue += float(order.total_amount)

    # 🔴 BUG CRÍTICO: N+1 masivo iterando items de 10k orders
    total_items_sold = 0
    for order in all_orders[:10000]:
        for item in order.items.all():
            total_items_sold += item.quantity

    # 🔴 BUG: También carga 500k transacciones en memoria
    all_transactions = list(Transaction.objects.all())
    total_transactions = len(all_transactions)

    # 🟡 BUG: Conteo de métodos en Python en vez de values().annotate(Count)
    payment_methods = {}
    for txn in all_transactions:
        method = txn.method
        if method not in payment_methods:
            payment_methods[method] = 0
        payment_methods[method] += 1

    # 🔴 BUG: sorted() de 500k objetos en Python en vez de order_by en DB
    recent_orders = sorted(all_orders, key=lambda o: o.created_at, reverse=True)[:50]

    return render(request, 'analytics/dashboard.html', {
        'total_orders': total_orders,
        'total_revenue': round(total_revenue, 2),
        'total_items_sold': total_items_sold,
        'total_transactions': total_transactions,
        'payment_methods': payment_methods,
        'recent_orders': recent_orders,
    })


def customer_ranking(request):
    """
    🔴 BUG #3 - AVANZADO: Carga 100k usuarios en memoria
    🟢 BUG #1 - NOVATO: N+1 para profile y orders
    🔴 BUG #5 - AVANZADO: sorted() en Python
    🟡 BUG #9 - INTERMEDIO: Sin paginación
    """
    # 🔴 BUG: Carga 100k usuarios
    customers = CustomUser.objects.filter(is_superuser=False)

    ranking = []
    for customer in customers:
        # 🟢 BUG: N+1 para profile
        try:
            profile = customer.profile
            city = profile.city
        except CustomerProfile.DoesNotExist:
            city = 'Sin Perfil'

        # 🟢 BUG: N+1 para orders
        orders = customer.orders.all()
        # 🟢 BUG: len() en vez de .count()
        order_count = len(orders)

        # 🟡 BUG: Suma en Python en vez de annotate(Sum)
        total_spent = sum(float(o.total_amount) for o in orders)

        ranking.append({
            'name': f"{customer.first_name} {customer.last_name}",
            'email': customer.email,
            'city': city,
            'order_count': order_count,
            'total_spent': round(total_spent, 2),
        })

    # 🔴 BUG: sorted() en Python de 100k registros
    ranking = sorted(ranking, key=lambda x: x['total_spent'], reverse=True)[:100]

    return render(request, 'analytics/customer_ranking.html', {'ranking': ranking})
