from django.urls import path

from . import views

urlpatterns = [
    path('', views.purchase_list, name='purchase'),
    path('create/', views.purchase_create, name='purchase_create'),
    path('edit/<int:pk>/', views.purchase_edit, name='purchase_edit'),
    path('delete/<int:pk>/', views.purchase_delete, name='purchase_delete'),

    path('item/create/', views.purchase_item_create, name='purchase_item_create'),
    path('item/edit/<int:pk>/', views.purchase_item_edit, name='purchase_item_edit'),
    path('item/delete/<int:pk>/', views.purchase_item_delete, name='purchase_item_delete'),
]
