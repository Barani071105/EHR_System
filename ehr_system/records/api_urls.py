"""
API URL Configuration for Records App
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import RecordViewSet, ReportViewSet

app_name = 'records_api'

# Create a router and register viewsets
router = DefaultRouter()
router.register(r'records', RecordViewSet, basename='record')
router.register(r'reports', ReportViewSet, basename='report')

# The API URLs are determined automatically by the router
urlpatterns = [
    path('', include(router.urls)),
]
