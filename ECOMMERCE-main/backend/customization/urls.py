from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_nested import routers
from .views import CustomizationRequestViewSet, CustomizationMessageViewSet, CustomizationQuoteViewSet

# Create a router for customization requests
router = DefaultRouter()
router.register(r'requests', CustomizationRequestViewSet, basename='customization-request')

# Create nested routers for messages and quotes
customization_router = routers.NestedSimpleRouter(router, r'requests', lookup='customization_request')
customization_router.register(r'messages', CustomizationMessageViewSet, basename='customization-message')
customization_router.register(r'quotes', CustomizationQuoteViewSet, basename='customization-quote')

urlpatterns = [
    path('', include(router.urls)),
    path('', include(customization_router.urls)),
]