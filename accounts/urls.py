from django.urls import path

from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('access-denied/', views.access_denied, name='access_denied'),

    path('user/', views.user_list, name='user'),
    path('user/create/', views.user_create, name='user_create'),
    path('user/edit/<int:pk>/', views.user_edit, name='user_edit'),
    path('user/delete/<int:pk>/', views.user_delete, name='user_delete'),
]
