"""
Prediction URLs
Routes for AI prediction service
"""

from django.urls import path
from . import views

app_name = 'prediction'

urlpatterns = [
    # Prediction endpoints
    path('brain/', views.BrainTumorView.as_view(), name='brain_tumor'),
    path('ecg/', views.ECGView.as_view(), name='ecg'),
    path('diabetes/', views.DiabetesView.as_view(), name='diabetes'),
    
    # Service health check
    path('status/', views.PredictionStatusView.as_view(), name='status'),
]
