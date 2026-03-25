from django.urls import path
from . import views

app_name = 'analytics'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('customers/', views.customer_ranking, name='customer_ranking'),
]
