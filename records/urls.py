from django.urls import path
from . import views

urlpatterns = [
    path('', views.medical_record_list, name='medical_record_list'),
    path('<int:pk>/', views.medical_record_detail, name='medical_record_detail'),
    path('create/', views.medical_record_create, name='medical_record_create'),
    path('<int:pk>/update/', views.medical_record_update, name='medical_record_update'),
    path('<int:pk>/delete/', views.medical_record_delete, name='medical_record_delete'),
    # Test Results
    path('<int:record_pk>/test/create/', views.test_result_create, name='test_result_create'),
    path('test/<int:pk>/update/', views.test_result_update, name='test_result_update'),
    path('test/<int:pk>/delete/', views.test_result_delete, name='test_result_delete'),
    # Allergies
    path('allergy/', views.allergy_list, name='allergy_list'),
    path('allergy/create/', views.allergy_create, name='allergy_create'),
    path('allergy/<int:pk>/', views.allergy_detail, name='allergy_detail'),
    path('allergy/<int:pk>/update/', views.allergy_update, name='allergy_update'),
    path('allergy/<int:pk>/delete/', views.allergy_delete, name='allergy_delete'),
    # Current Medications
    path('medication/', views.current_medication_list, name='current_medication_list'),
    path('medication/create/', views.current_medication_create, name='current_medication_create'),
    path('medication/<int:pk>/', views.current_medication_detail, name='current_medication_detail'),
    path('medication/<int:pk>/update/', views.current_medication_update, name='current_medication_update'),
    path('medication/<int:pk>/delete/', views.current_medication_delete, name='current_medication_delete'),
]