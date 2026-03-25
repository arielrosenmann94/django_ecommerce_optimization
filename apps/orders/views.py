from django.shortcuts import render, get_object_or_404
from .models import Order, OrderItem
from apps.catalogue.models import Product


def order_list(request):
    """
    🟢 BUG #1 - NOVATO: N+1 para customer e items
    No usa select_related('customer') ni prefetch_related('items').
    Cuenta items en Python.
    
    🟡 BUG #9 - INTERMEDIO: Sin paginación
    Solo limita a 200 manualmente con slicing, sin Paginator de Django.
    """
    # 🟡 BUG: Sin paginación real, hardcodeado a 200
    orders = Order.objects.all().order_by('-created_at')[:200]

    order_data = []
    for order in orders:
        # 🟢 BUG: N+1 por customer
        customer_name = f"{order.customer.first_name} {order.customer.last_name}"
        # 🟢 BUG: N+1 por items count
        item_count = order.items.count()
        order_data.append({
            'order': order,
            'customer_name': customer_name,
            'item_count': item_count,
        })

    return render(request, 'orders/order_list.html', {'orders': order_data})


def order_detail(request, pk):
    """
    🟢 BUG #2 - NOVATO CRÍTICO: Usa .get() en un loop
    Para cada OrderItem, hace Product.objects.get() en vez de select_related.
    
    🟡 BUG #4 - INTERMEDIO: Total calculado en Python
    """
    order = get_object_or_404(Order, pk=pk)

    # 🟢 BUG: No usa select_related('product')
    items = order.items.all()

    item_details = []
    for item in items:
        # 🟢 BUG CRÍTICO: .get() por cada item = 1 query por item
        product = Product.objects.get(pk=item.product_id)
        item_details.append({
            'product_name': product.name,
            'product_price': product.price,
            'quantity': item.quantity,
            'subtotal': item.quantity * item.unit_price,
        })

    # 🟡 BUG: Total en Python en vez de aggregate(Sum)
    total = sum(d['subtotal'] for d in item_details)

    return render(request, 'orders/order_detail.html', {
        'order': order,
        'items': item_details,
        'total': total,
        # 🟢 BUG: N+1 extra por customer
        'customer_name': f"{order.customer.first_name} {order.customer.last_name}",
    })


def checkout_simulation(request):
    """
    🟢 BUG #1 - NOVATO: N+1 por category sin select_related
    🟡 BUG #3 - INTERMEDIO: len() en vez de .count() / .filter(stock__gt=0)
    🟡 BUG #9 - INTERMEDIO: Sin paginación, carga 50k productos
    """
    # 🟡 BUG: Carga TODOS los 50k productos sin filtrar en la DB
    all_products = Product.objects.all()

    in_stock = []
    out_of_stock = []
    for product in all_products:
        # 🟢 BUG: N+1 por category
        if product.stock > 0:
            in_stock.append({
                'name': product.name,
                'stock': product.stock,
                'category': product.category.name,
            })
        else:
            out_of_stock.append({
                'name': product.name,
                'category': product.category.name,
            })

    return render(request, 'orders/checkout.html', {
        # 🟡 BUG: len() en vez de .count() o .filter(stock__gt=0).count()
        'in_stock_count': len(in_stock),
        'out_of_stock_count': len(out_of_stock),
        'in_stock_sample': in_stock[:100],
        'out_of_stock_sample': out_of_stock[:50],
    })
