from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    """Custom user model for the e-commerce platform."""
    phone = models.CharField(max_length=20, blank=True)
    
    class Meta:
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'

    def __str__(self):
        return self.email or self.username


class CustomerProfile(models.Model):
    """Extended profile for customers. Intentionally NO db_index on user FK."""
    user = models.OneToOneField(
        'users.CustomUser',
        on_delete=models.CASCADE,
        related_name='profile'
    )
    # BUG: No db_index on these fields that will be filtered/searched
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    address = models.TextField()
    # BUG: Heavy field always loaded even when not needed
    bio = models.TextField(blank=True, default='')
    avatar_url = models.URLField(blank=True, default='')
    date_of_birth = models.DateField(null=True, blank=True)
    loyalty_points = models.IntegerField(default=0)

    def __str__(self):
        return f"Profile: {self.user}"
