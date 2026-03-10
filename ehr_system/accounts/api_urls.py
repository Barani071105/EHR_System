"""
API URL Configuration for Accounts App
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api_views import PatientProfileViewSet, HospitalProfileViewSet

app_name = 'accounts_api'

# Create a router and register viewsets
router = DefaultRouter()
router.register(r'patients', PatientProfileViewSet, basename='patient')
router.register(r'hospitals', HospitalProfileViewSet, basename='hospital')

# The API URLs are determined automatically by the router
urlpatterns = [
    path('', include(router.urls)),
]
