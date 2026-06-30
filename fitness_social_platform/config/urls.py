from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

# Swagger/OpenAPI Documentation
schema_view = get_schema_view(
    openapi.Info(
        title="FitConnect API",
        default_version='v1',
        description="Comprehensive Fitness Social Platform API",
        terms_of_service="https://www.fitconnect.com/terms/",
        contact=openapi.Contact(email="support@fitconnect.com"),
        license=openapi.License(name="BSD License"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/auth/', include('apps.users.urls')),
    path('api/v1/users/', include('apps.users.urls_profile')),
    path('api/v1/social/', include('apps.social.urls')),
    path('api/v1/fitness/', include('apps.fitness.urls')),
    path('api/v1/nutrition/', include('apps.nutrition.urls')),
    path('api/v1/community/', include('apps.community.urls')),
    path('api/v1/experts/', include('apps.experts.urls')),
    path('api/v1/gamification/', include('apps.gamification.urls')),
    path('api/v1/notifications/', include('apps.notifications.urls')),
    path('api/v1/ai/', include('apps.ai.urls')),
    
    # API Documentation
    path('api/docs/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('api/redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)