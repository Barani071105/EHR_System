from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from accounts import views

urlpatterns = [
    # Web UI Routes
    path('', views.home, name='home'),
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('hospital/', include('hospital.urls')),
    path('records/', include('records.urls')),
    path('prediction/', include('prediction.urls')),  # AI Prediction Routes
    
    # REST API Routes
    path('api/v1/auth/', include('accounts.api_urls')),
    path('api/v1/hospital/', include('hospital.api_urls')),
    path('api/v1/records/', include('records.api_urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
