from django.contrib import admin
from .models import CustomUser, CustomerProfile

admin.site.register(CustomUser)
admin.site.register(CustomerProfile)
