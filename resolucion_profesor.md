# Guía de Resolución para el Profesor - SlowMart E-Commerce

Este proyecto contiene **bugs de rendimiento intencionales** a nivel novato y avanzado, distribuidos a lo largo de una arquitectura profesional multi-app.

---

## 🔧 Configuración del Entorno

El proyecto usa `.env` con `django-environ`. Las variables `SECRET_KEY`, `DEBUG` y `ALLOWED_HOSTS` están externalizadas.

```
# .env
SECRET_KEY=...
DEBUG=True
ALLOWED_HOSTS=*
```

---

## 📁 Estructura del Proyecto

```
apps/
├── analytics/    → Dashboard, Ranking, Seed Script
├── catalogue/    → Category, Brand, Product
├── orders/       → Order, OrderItem
├── payments/     → Transaction
├── reviews/      → ProductReview
└── users/        → CustomUser, CustomerProfile
```

---

## 🐛 BUGS Y SOLUCIONES

### 1. N+1 Queries (Nivel Novato)

**Archivo:** `apps/catalogue/views.py` → `product_list()`
**Problema:** `Product.objects.all()` sin `select_related` ni `prefetch_related`. En el loop se accede a `product.category.name`, `product.brand.name` y `product.reviews.all()`.
**Impacto:** ~150.000+ queries para 50k productos.

```python
# ❌ Código actual
products = Product.objects.all()
for p in products:
    p.category.name  # query
    p.brand.name     # query
    p.reviews.all()  # query

# ✅ Solución
products = Product.objects.select_related('category', 'brand').annotate(
    review_count=Count('reviews'),
    avg_rating=Avg('reviews__rating')
)
```

---

### 2. `.get()` dentro de un Loop (Nivel Novato Crítico)

**Archivo:** `apps/orders/views.py` → `order_detail()`
**Problema:** Para cada `OrderItem`, hace `Product.objects.get(pk=item.product_id)`.

```python
# ❌ Código actual
for item in items:
    product = Product.objects.get(pk=item.product_id)

# ✅ Solución
items = order.items.select_related('product').all()
```

---

### 3. `len(queryset)` en vez de `.count()` (Nivel Novato)

**Archivo:** `apps/analytics/views.py` → `dashboard()`, `customer_ranking()`
**Problema:** `len(all_orders)` carga 500k registros a memoria.

```python
# ❌ Código actual
all_orders = list(Order.objects.all())
total_orders = len(all_orders)

# ✅ Solución
total_orders = Order.objects.count()
```

---

### 4. Agregación en Python en vez de `aggregate()` (Nivel Intermedio)

**Archivo:** `apps/analytics/views.py` → `dashboard()`
**Problema:** Itera 500k Orders en Python para sumar `total_amount`.

```python
# ❌ Código actual
total_revenue = 0
for order in all_orders:
    total_revenue += float(order.total_amount)

# ✅ Solución
from django.db.models import Sum
total_revenue = Order.objects.aggregate(t=Sum('total_amount'))['t'] or 0
```

---

### 5. `sorted()` de Python en vez de `.order_by()` (Nivel Avanzado)

**Archivo:** `apps/analytics/views.py` → `dashboard()`, `apps/catalogue/views.py` → `category_stats()`
**Problema:** Ordena listas enormes en Python.

```python
# ❌ Código actual
recent = sorted(all_orders, key=lambda o: o.created_at, reverse=True)[:50]

# ✅ Solución
recent = Order.objects.select_related('customer').order_by('-created_at')[:50]
```

---

### 6. `len(qs) > 0` en vez de `.exists()` (Nivel Avanzado)

**Archivo:** `apps/catalogue/views.py` → `category_stats()`
**Problema:** `len(products) > 0` carga todos los productos en memoria.

```python
# ❌ Código actual
if len(products) > 0:

# ✅ Solución
if products.exists():
```

---

### 7. Mal uso de `.defer()` (Nivel Avanzado)

**Archivo:** `apps/catalogue/views.py` → `product_search()`
**Problema:** Usa `defer('description')` pero luego accede a `product.description` en el loop, forzando una query individual por cada producto.

```python
# ❌ Código actual
products = Product.objects.defer('description', 'specifications')
for p in products:
    p.description[:200]  # query extra por cada uno

# ✅ Solución: No usar defer si vas a acceder al campo, o usar .only()
products = Product.objects.only('name', 'price', 'description', 'category')
```

---

### 8. Falta de índices en BD (Nivel Intermedio)

**Archivos:** Todos los `models.py`
**Problema:** Campos como `Order.status`, `Order.created_at`, `Product.price` no tienen `db_index=True`.

```python
# ✅ Solución: Añadir db_index o Meta.indexes
class Order(models.Model):
    status = models.CharField(max_length=20, db_index=True)

    class Meta:
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['status', '-created_at']),
        ]
```

---

### 9. `{% include %}` dentro de loops grandes (Nivel Intermedio)

**Archivo:** `templates/catalogue/product_list.html`
**Problema:** `{% include 'partials/product_card.html' %}` se ejecuta para cada producto (50k veces).

```html
<!-- ❌ Código actual -->
{% for item in products %}
    {% include 'catalogue/partials/product_card.html' %}
{% endfor %}

<!-- ✅ Solución: inline the partial or use {% cache %} -->
```

---

### 10. Sin paginación en las vistas (Nivel Intermedio)

**Archivos:** Todas las vistas en `catalogue/`, `orders/`, `analytics/`
**Problema:** Las vistas cargan miles o millones de registros sin paginación, saturando la memoria y haciendo que el navegador se congele.

```python
# ❌ Código actual
products = Product.objects.all()  # 50.000 productos de golpe

# ✅ Solución: Usar Paginator de Django
from django.core.paginator import Paginator

products = Product.objects.select_related('category', 'brand').all()
paginator = Paginator(products, 25)  # 25 por página
page_number = request.GET.get('page')
page_obj = paginator.get_page(page_number)
```

---

## 📊 Resumen de Bugs por Nivel

| Emoji | Nivel | Bugs |
|---|---|---|
| 🟢 | Novato | #1 N+1 queries, #2 `.get()` en loop, #3 `len()` vs `.count()` |
| 🟡 | Intermedio | #4 Agregación en Python, #8 Faltan índices, #9 `{% include %}` en loops, #10 Sin paginación |
| 🔴 | Avanzado | #5 `sorted()` vs `.order_by()`, #6 `len()>0` vs `.exists()`, #7 Abuso de `.defer()` |

## 📊 Criterios de Evaluación Sugeridos

| Criterio | Peso |
|---|---|
| Reducción de queries (Django Debug Toolbar) | 30% |
| Uso correcto de `select_related` / `prefetch_related` | 20% |
| Uso de `aggregate()` / `annotate()` | 15% |
| Implementación de paginación | 10% |
| Añadir índices a modelos | 10% |
| Uso de `.exists()`, `.count()`, `.only()` | 10% |
| Documentación de cambios | 5% |
