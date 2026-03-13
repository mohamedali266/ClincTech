"""
URL configuration for the licensing app.
"""
from django.urls import path
from . import views

app_name = 'licensing'

urlpatterns = [
    path('activate/', views.activate_license, name='activate'),
    path('expired/', views.license_expired, name='expired'),
    path('renew/', views.renew_license, name='renew'),
    path('status/', views.license_status, name='status'),
    path('machine-id/', views.machine_id_view, name='machine_id'),
]
