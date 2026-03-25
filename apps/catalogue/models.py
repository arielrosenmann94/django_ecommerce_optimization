from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=255)
    # BUG: slug sin db_index, se usa en URLs para filtrar
    slug = models.SlugField(max_length=255, unique=True)
    description = models.TextField(blank=True)
    parent = models.ForeignKey(
        'self', on_delete=models.CASCADE,
        null=True, blank=True, related_name='children'
    )

    class Meta:
        verbose_name_plural = 'Categories'

    def __str__(self):
        return self.name


class Brand(models.Model):
    name = models.CharField(max_length=255)
    # BUG: No index on name, commonly searched
    logo_url = models.URLField(blank=True, default='')
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE, related_name='products')
    name = models.CharField(max_length=255)
    # BUG: No db_index on sku which is used for lookups
    sku = models.CharField(max_length=100, unique=True)
    # BUG: No db_index on price, which is used for filtering/ordering
    price = models.DecimalField(max_digits=10, decimal_places=2)
    compare_at_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    # BUG: Heavy text field always loaded by default
    description = models.TextField(blank=True, default='')
    # BUG: Another heavy field
    specifications = models.JSONField(default=dict, blank=True)
    stock = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    image_url = models.URLField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name
