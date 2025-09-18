from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_nested import routers
from .views import ProductViewSet, ProductImageViewSet, ProductVariantViewSet, CategoryViewSet

# Create a router for products
router = DefaultRouter()
router.register(r'categories', CategoryViewSet)
router.register(r'products', ProductViewSet)

# Create nested routers for product images and variants
product_router = routers.NestedSimpleRouter(router, r'products', lookup='product')
product_router.register(r'images', ProductImageViewSet, basename='product-images')
product_router.register(r'variants', ProductVariantViewSet, basename='product-variants')

urlpatterns = [
    path('', include(router.urls)),
    path('', include(product_router.urls)),
]