from django.urls import path

from . import views

urlpatterns = [
    # Category
    path('category/', views.category_list, name='category'),
    path('category/create/', views.category_create, name='category_create'),
    path('category/edit/<int:pk>/', views.category_edit, name='category_edit'),
    path('category/delete/<int:pk>/', views.category_delete, name='category_delete'),

    # Inventory (products)
    path('inventory/', views.inventory_list, name='inventory'),
    path('inventory/create/', views.inventory_create, name='inventory_create'),
    path('inventory/edit/<int:pk>/', views.inventory_edit, name='inventory_edit'),
    path('inventory/delete/<int:pk>/', views.inventory_delete, name='inventory_delete'),
]
