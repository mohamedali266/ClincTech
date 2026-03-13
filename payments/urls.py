from django.urls import path
from . import views

urlpatterns = [
    path('', views.invoice_list, name='payment_list'),
    path('create/', views.invoice_create, name='payment_create'),
    path('<int:pk>/', views.invoice_detail, name='payment_detail'),
    path('<int:pk>/update/', views.invoice_update, name='payment_update'),
    path('<int:pk>/delete/', views.invoice_delete, name='payment_delete'),
    path('patient-search/', views.patient_search, name='patient_search'),
]
