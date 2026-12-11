from django.urls import path

from . import views

urlpatterns = [
    path('', views.sale_list, name='sale'),
    path('create/', views.sale_create, name='sale_create'),
    path('edit/<int:pk>/', views.sale_edit, name='sale_edit'),
    path('delete/<int:pk>/', views.sale_delete, name='sale_delete'),

    path('item/create/', views.sale_item_create, name='sale_item_create'),
    path('item/edit/<int:pk>/', views.sale_item_edit, name='sale_item_edit'),
    path('item/delete/<int:pk>/', views.sale_item_delete, name='sale_item_delete'),
]
