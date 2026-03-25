# 🐌 SlowMart - E-Commerce con Problemas de Rendimiento

**SlowMart** es un proyecto Django de e-commerce completo, diseñado intencionalmente con múltiples problemas de rendimiento a nivel de consultas SQL, uso de memoria y renderizado de templates. Su objetivo es servir como entorno de práctica para que estudiantes aprendan y apliquen técnicas de optimización en Django.

> [!CAUTION]
> ## ⛔ Atención Estudiantes — No leer `resolucion_profesor.md`
>
> Este repositorio incluye el archivo **`resolucion_profesor.md`** que contiene las **resoluciones completas** de todos los problemas de rendimiento del proyecto. **No lo lean.**
>
> El objetivo de este ejercicio es que ustedes exploren, diagnostiquen y resuelvan los problemas por su cuenta para **fomentar el aprendizaje real**.
>
> **Se recomienda eliminar este archivo de su copia local** antes de comenzar a trabajar:
>
> ```bash
> rm resolucion_profesor.md
> ```
>
> 🤖 **Importante si usan editores con IA integrada** (Cursor, Copilot, Windsurf, etc.): eliminen el archivo **antes** de empezar, ya que estas herramientas podrían leer su contenido y revelarles las respuestas automáticamente, arruinando el ejercicio.

## 🏗️ Arquitectura

El proyecto sigue una arquitectura profesional multi-app:

```
apps/
├── users/        → Usuarios y perfiles de cliente
├── catalogue/    → Categorías, marcas y productos
├── orders/       → Pedidos e items de pedido
├── payments/     → Transacciones de pago
├── reviews/      → Reseñas de productos
└── analytics/    → Dashboard y ranking de clientes
```

## 📊 Datos de Prueba

El proyecto incluye un comando de seed que genera **más de 2 millones de registros**:

| Entidad | Cantidad |
|---|---|
| Categorías | 100 |
| Marcas | 150 |
| Productos | 50.000 |
| Clientes | 100.000 |
| Pedidos | 500.000 |
| Items de Pedido | ~1.500.000 |
| Transacciones | 500.000 |
| Reseñas | 100.000 |

## 🛠️ Tecnologías

- Python 3.12+
- Django 6.x
- SQLite
- Django Debug Toolbar
- Faker (generación de datos)
- django-environ (variables de entorno)

---

# 🎓 Guía para Estudiantes

## Objetivo

Este proyecto tiene **bugs de rendimiento intencionales**. Tu misión es identificarlos y corregirlos utilizando las herramientas del ORM de Django. Al finalizar, cada vista debería cargar en menos de 1 segundo y ejecutar menos de 10 queries.

## Instalación paso a paso

### 1. Clonar el repositorio

```bash
git clone <URL_DEL_REPOSITORIO>
cd django_ecommerce_optimization
```

### 2. Crear entorno virtual

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar el archivo `.env`

Crea un archivo `.env` en la raíz del proyecto (al mismo nivel que `manage.py`):

```bash
cp .env.example .env
```

Luego edita el archivo `.env` y genera tu propia `SECRET_KEY`. Puedes generar una ejecutando:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Copia el resultado y pégalo en tu `.env`:

```env
SECRET_KEY=tu-clave-generada-aqui
DEBUG=True
ALLOWED_HOSTS=*
```

> 💡 **Atajo con Makefile:** Si tienes `make` instalado, puedes ejecutar `make setup` para crear el entorno virtual e instalar dependencias automáticamente.

### 5. Aplicar migraciones

```bash
python manage.py migrate
```

### 6. Poblar la base de datos con datos de prueba

```bash
python manage.py seed_world_class
```

> ⚠️ **Nota:** Este proceso tarda varios minutos porque genera más de 2 millones de registros. Solo necesitas ejecutarlo una vez.

### 7. Crear un superusuario (opcional, para acceder al admin)

```bash
python manage.py createsuperuser
```

### 8. Ejecutar el servidor

```bash
python manage.py runserver
```

Abre tu navegador en `http://127.0.0.1:8000/`

## 🔍 Herramientas para diagnosticar

### Django Debug Toolbar
Ya viene instalado y configurado. Verás un panel a la derecha de cada página que muestra:
- **Cantidad de queries SQL** ejecutadas
- **Tiempo de cada query**
- **Queries duplicadas**

### Páginas disponibles

| URL | Vista | Descripción |
|---|---|---|
| `/` | Catálogo | Listado de todos los productos |
| `/search/?q=texto` | Búsqueda | Buscar productos por nombre |
| `/categories/` | Categorías | Estadísticas por categoría |
| `/orders/` | Pedidos | Últimos 200 pedidos |
| `/orders/<id>/` | Detalle | Detalle de un pedido específico |
| `/orders/checkout/` | Checkout | Simulación de verificación de stock |
| `/analytics/` | Dashboard | Métricas generales de ventas |
| `/analytics/customers/` | Clientes | Ranking de clientes por gasto |

## 📋 Tu tarea

1. **Antes de optimizar**: Abre cada vista y toma un pantallazo del Django Debug Toolbar mostrando la cantidad de queries y el tiempo de carga.
2. **Optimiza**: Modifica los archivos en `apps/` para corregir los problemas de rendimiento.
3. **Después de optimizar**: Toma otro pantallazo mostrando la mejora.

### Conceptos clave que necesitarás

- `select_related()` y `prefetch_related()`
- `annotate()` y `aggregate()`
- `.count()` vs `len()`
- `.exists()` vs `len() > 0`
- `.only()` y `.defer()`
- `.order_by()` vs `sorted()`
- `db_index=True` en modelos
- `{% cache %}` en templates

¡Buena suerte! 🚀
