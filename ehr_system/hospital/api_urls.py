"""
API URL Configuration for Hospital App
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api_views import DoctorViewSet

app_name = 'hospital_api'

# Create a router and register viewsets
router = DefaultRouter()
router.register(r'doctors', DoctorViewSet, basename='doctor')

# The API URLs are determined automatically by the router
urlpatterns = [
    path('', include(router.urls)),
]
