from django.urls import path
from . import views

urlpatterns = [
    path('', views.orders_list, name='orders_list'),
    path('<int:order_id>/confirmation/', views.order_confirmation, name='order_confirmation'),
    path('<int:order_id>/cancel/', views.cancel_order, name='cancel_order'),
]
