from django.urls import path
from . import views

urlpatterns = [
    path('', views.financial_dashboard, name='financial_dashboard'),
    path('daily/', views.daily_report, name='daily_report'),
    path('weekly/', views.weekly_report, name='weekly_report'),
    path('monthly/', views.monthly_report, name='monthly_report'),
    path('doctor-performance/', views.doctor_performance_report, name='doctor_performance'),
]
