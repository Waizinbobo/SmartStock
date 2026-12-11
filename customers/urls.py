from django.urls import path

from . import views

urlpatterns = [
    path('', views.customer_list, name='customer'),
    path('create/', views.customer_create, name='customer_create'),
    path('edit/<int:pk>/', views.customer_edit, name='customer_edit'),
    path('delete/<int:pk>/', views.customer_delete, name='customer_delete'),
]
