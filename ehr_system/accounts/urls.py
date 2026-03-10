from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('register/', views.register_patient, name='register'),
    path('login/', views.user_login, name='user_login'),
    path('hospital-login/', views.hospital_login, name='hospital_login'),
    path('logout/', views.user_logout, name='logout'),
]
