# 🐌 SlowMart - E-Commerce con Problemas de Rendimiento

> 📚 **Nota para reclutadores y visitantes:** Este repositorio es un **ejercicio práctico diseñado por mi** como parte de un programa de formación intensivo en **Python y Django de más de 400 horas**. Los problemas de rendimiento que contiene son **intencionales** y tienen fines pedagógicos — el objetivo es que los estudiantes diagnostiquen, analicen y resuelvan cada uno aplicando buenas prácticas de ingeniería de software. No es un proyecto con errores: es una herramienta de enseñanza.

**SlowMart** es un e-commerce completo construido con Django, que simula un entorno de producción real con más de 2 millones de registros. El proyecto incluye deliberadamente múltiples problemas de rendimiento a nivel de consultas SQL, uso de memoria y renderizado de templates, para que los estudiantes practiquen técnicas de optimización en un escenario realista y desafiante.

> [!CAUTION]
>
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

El proyecto incluye un comando de seed que genera **más de 2.350.000 registros** sintéticos (productos, clientes, pedidos, transacciones, reseñas, etc.). Consulta la sección **[Paso 6: Poblar la base de datos](#6-poblar-la-base-de-datos-con-datos-de-prueba-seed)** más abajo para el detalle completo.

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

### 6. Poblar la base de datos con datos de prueba (Seed)

Para que el proyecto funcione y tenga sentido optimizar, necesitamos **una base de datos con muchos datos**. Sin datos, las vistas cargan instantáneamente y no se pueden detectar los problemas de rendimiento.

Para esto usamos un **Management Command** de Django: un script Python que se ejecuta desde la terminal con `manage.py`. El comando se llama `seed_world_class` y se encuentra en:

```
apps/analytics/management/commands/seed_world_class.py
```

#### ¿Cómo se ejecuta?

```bash
python manage.py seed_world_class
```

#### ¿Qué hace internamente?

1. **Limpia datos anteriores** — Borra todos los registros previos (excepto el superusuario) para empezar de cero.
2. **Genera datos falsos** — Usa la librería [Faker](https://faker.readthedocs.io/) para crear nombres, direcciones, emails, textos y datos realistas en español.
3. **Inserta masivamente** — Usa `bulk_create()` de Django para insertar miles de registros de golpe en lotes (de 5.000 a 10.000 por vez), lo que es mucho más rápido que crear uno por uno.
4. **Relaciona las entidades** — Cada producto se asigna a una categoría y marca aleatorias, cada pedido a un cliente, cada item a un pedido y producto, etc.

#### ¿Cuántos datos genera?

| Entidad         | Modelo Django     | Cantidad       | Descripción                               |
| --------------- | ----------------- | -------------- | ----------------------------------------- |
| Categorías      | `Category`        | 100            | Categorías de productos                   |
| Marcas          | `Brand`           | 150            | Marcas/fabricantes                        |
| Productos       | `Product`         | 50.000         | Productos con precio, stock y descripción |
| Usuarios        | `CustomUser`      | 100.000        | Cuentas de usuario (clientes)             |
| Perfiles        | `CustomerProfile` | 100.000        | Perfil con ciudad, dirección y puntos     |
| Pedidos         | `Order`           | 500.000        | Pedidos con estado y dirección de envío   |
| Items de Pedido | `OrderItem`       | ~1.500.000     | De 1 a 4 items por pedido (aleatorio)     |
| Transacciones   | `Transaction`     | 500.000        | Pagos con método y estado                 |
| Reseñas         | `ProductReview`   | 100.000        | Reseñas con rating de 1 a 5 estrellas     |
| **TOTAL**       |                   | **~2.350.000** |                                           |

#### ¿Qué debería ver en la terminal?

Al ejecutar el comando verás algo como esto:

```
🗑️  Limpiando datos anteriores...
📁 Creando Categorías...
🏷️  Creando Marcas...
📦 Creando 50.000 Productos (esto toma un momento)...
👤 Creando 100.000 Clientes...
👤 Creando perfiles de cliente...
🛒 Creando 500.000 Pedidos (esto tardará varios minutos)...
📋 Creando ~1.500.000 Items de Pedido...
💳 Creando 500.000 Transacciones...
⭐ Creando 100.000 Reseñas...
✅ ¡Base de datos poblada exitosamente!
```

> ⚠️ **Este proceso tarda entre 5 y 15 minutos** dependiendo de tu computadora, porque genera más de 2 millones de registros en SQLite. Solo necesitas ejecutarlo **una vez**.
>
> 💡 Si el comando falla o se interrumpe, simplemente vuelve a ejecutarlo. El comando limpia todo antes de empezar, así que no quedan datos duplicados.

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

| URL                     | Vista      | Descripción                         |
| ----------------------- | ---------- | ----------------------------------- |
| `/`                     | Catálogo   | Listado de todos los productos      |
| `/search/?q=texto`      | Búsqueda   | Buscar productos por nombre         |
| `/categories/`          | Categorías | Estadísticas por categoría          |
| `/orders/`              | Pedidos    | Últimos 200 pedidos                 |
| `/orders/<id>/`         | Detalle    | Detalle de un pedido específico     |
| `/orders/checkout/`     | Checkout   | Simulación de verificación de stock |
| `/analytics/`           | Dashboard  | Métricas generales de ventas        |
| `/analytics/customers/` | Clientes   | Ranking de clientes por gasto       |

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
