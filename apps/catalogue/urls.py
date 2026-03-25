from django.urls import path
from . import views

app_name = 'catalogue'

urlpatterns = [
    path('', views.product_list, name='product_list'),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),
    path('search/', views.product_search, name='product_search'),
    path('categories/', views.category_stats, name='category_stats'),
]
