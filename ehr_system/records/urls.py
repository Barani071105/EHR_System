from django.urls import path
from . import views

app_name = 'records'

urlpatterns = [
    path('view/', views.view_records, name='view_records'),
    path('patient-lookup/', views.patient_records_for_hospital, name='patient_lookup'),
    path('add/', views.add_record, name='add_record'),
]
