from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_overview, name='dashboard_overview'),
    path('analytics/', views.analytics_view, name='analytics'),
    path('analytics/api/', views.analytics_api, name='analytics_api'),
    path('reports/', views.reports_view, name='reports'),
    path('customers/', views.customers_view, name='customers'),
]
