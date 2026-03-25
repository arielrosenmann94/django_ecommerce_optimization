from django.shortcuts import render
from .models import Product, Category, Brand


def product_list(request):
    """
    🟢 BUG #1 - NOVATO: N+1 Queries
    No usa select_related('category', 'brand') ni prefetch_related('reviews').
    Calcula el rating promedio iterando en Python.
    
    🟡 BUG #9 - INTERMEDIO: Sin paginación
    Carga los 50.000 productos de golpe sin paginar.
    
    🟡 BUG #10 - INTERMEDIO: {% include %} en loop
    El template usa {% include %} para cada producto, ralentizando el render.
    """
    # 🟢 BUG: No usa select_related ni prefetch_related
    products = Product.objects.all()

    product_data = []
    for product in products:
        # 🟢 BUG: N+1 - cada acceso genera 1 query extra
        cat_name = product.category.name
        brand_name = product.brand.name

        # 🟢 BUG: Otra query para las reviews de cada producto
        reviews = product.reviews.all()
        review_count = reviews.count()  # 🟢 BUG: Otra query más
        if review_count > 0:
            # 🟡 BUG: Promedio calculado en Python en vez de annotate()
            avg_rating = sum(r.rating for r in reviews) / review_count
        else:
            avg_rating = 0

        product_data.append({
            'product': product,
            'category_name': cat_name,
            'brand_name': brand_name,
            'review_count': review_count,
            'avg_rating': round(avg_rating, 1),
        })

    return render(request, 'catalogue/product_list.html', {'products': product_data})


def product_detail(request, pk):
    """
    🟢 BUG #2 - NOVATO: Queries separadas para relaciones
    Hace queries individuales para category y brand en vez de select_related.
    
    🟡 BUG #9 - INTERMEDIO: Sin paginación de reviews
    Carga TODAS las reviews del producto sin limitar.
    """
    # 🟢 BUG: Query sin select_related
    product = Product.objects.get(pk=pk)
    # 🟢 BUG: Query separada innecesaria
    category = Category.objects.get(pk=product.category_id)
    # 🟢 BUG: Query separada innecesaria
    brand = Brand.objects.get(pk=product.brand_id)
    # 🟡 BUG: Carga todas las reviews sin paginación
    reviews = list(product.reviews.all())
    # 🟡 BUG: Promedio en Python
    avg = sum(r.rating for r in reviews) / len(reviews) if reviews else 0

    return render(request, 'catalogue/product_detail.html', {
        'product': product,
        'category': category,
        'brand': brand,
        'reviews': reviews,
        'avg_rating': round(avg, 1),
    })


def product_search(request):
    """
    🔴 BUG #7 - AVANZADO: Mal uso de defer()
    Usa defer('description') pero luego accede al campo en el loop,
    forzando una query individual por cada producto.
    
    🟢 BUG #1 - NOVATO: N+1 por category sin select_related
    """
    query = request.GET.get('q', '')
    # 🔴 BUG: defer() en campos que luego se acceden = query extra por fila
    products = Product.objects.defer('description', 'specifications')

    if query:
        # 🟡 BUG: icontains sin índice full-text es lentísimo en 50k registros
        products = products.filter(name__icontains=query)

    results = []
    for product in products[:500]:
        results.append({
            'name': product.name,
            'price': product.price,
            # 🔴 BUG: Accede al campo deferido = 1 query extra por producto
            'description': product.description[:200],
            # 🟢 BUG: N+1 por category sin select_related
            'category': product.category.name,
        })

    return render(request, 'catalogue/product_search.html', {
        'results': results,
        'query': query,
    })


def category_stats(request):
    """
    🔴 BUG #5 - AVANZADO: sorted() de Python en vez de .order_by()
    🔴 BUG #6 - AVANZADO: len(qs) > 0 en vez de .exists()
    🟡 BUG #4 - INTERMEDIO: Suma en Python en vez de aggregate()
    """
    categories = Category.objects.all()

    stats = []
    for category in categories:
        products = category.products.all()
        # 🔴 BUG: len() fuerza evaluación del queryset completo
        count = len(products)

        # 🔴 BUG: len(qs) > 0 en vez de .exists()
        if len(products) > 0:
            # 🟡 BUG: Suma en Python en vez de aggregate(Sum/Avg)
            total_stock = sum(p.stock for p in products)
            avg_price = sum(p.price for p in products) / count
        else:
            total_stock = 0
            avg_price = 0

        stats.append({
            'category': category,
            'product_count': count,
            'total_stock': total_stock,
            'avg_price': round(float(avg_price), 2),
        })

    # 🔴 BUG: sorted() en Python en vez de .order_by() en la DB
    stats = sorted(stats, key=lambda x: x['product_count'], reverse=True)

    return render(request, 'catalogue/category_stats.html', {'stats': stats})
