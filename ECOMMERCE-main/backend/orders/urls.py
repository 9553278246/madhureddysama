from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_nested import routers
from . import views

router = DefaultRouter()
router.register('carts', views.CartViewSet, basename='cart')
router.register('cart-items', views.CartItemViewSet, basename='cart-item')
router.register('orders', views.OrderViewSet, basename='order')

urlpatterns = [
    path('', include(router.urls)),
]