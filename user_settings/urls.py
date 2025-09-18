from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from django.views.generic import RedirectView

schema_view = get_schema_view(
    openapi.Info(
        title="User Settings API",
        default_version='v1',
        description="API for user settings management",
        contact=openapi.Contact(email="contact@example.com"),
        license=openapi.License(name="BSD License"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    # Root URL - redirect to swagger documentation
    path('', RedirectView.as_view(url='/swagger/', permanent=False), name='index'),
    
    # Admin
    path('admin/', admin.site.urls),

    # API endpoints
    path('api/v1/accounts/', include('user_settings.apps.accounts.urls')),
    path('api/v1/addresses/', include('user_settings.apps.addresses.urls')),
    path('api/v1/orders/', include('user_settings.apps.orders.urls')),
    path('api/v1/reviews/', include('user_settings.apps.reviews.urls')),
    path('api/v1/vouchers/', include('user_settings.apps.vouchers.urls')),
    path('api/v1/password/', include('user_settings.apps.password.urls')),   # ✅ Added
    path('api/v1/wishlist/', include('user_settings.apps.wishlist.urls')), 
    path('api/v1/products/', include('user_settings.apps.products.urls')),
    path('api/v1/wishlist/', include('user_settings.apps.wishlist.urls')),
    path('api/v1/cart/', include('user_settings.apps.cart.urls')),
# ✅ Added

    # API documentation
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
