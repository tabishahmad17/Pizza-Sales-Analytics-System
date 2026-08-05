from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('menu/', views.menu_view, name='menu'),
    path('pizza/<str:pizza_type_id>/', views.pizza_detail, name='pizza_detail'),
]
