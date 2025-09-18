from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CustomAuthToken, UserRegistrationView,
    UserProfileViewSet, SellerProfileViewSet
)

router = DefaultRouter()
router.register(r'profiles', UserProfileViewSet)
router.register(r'sellers', SellerProfileViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('auth/token/', CustomAuthToken.as_view(), name='auth-token'),
    path('auth/register/', UserRegistrationView.as_view(), name='user-register'),
    path('sellers/register/', SellerProfileViewSet.as_view({'post': 'register'}), name='seller-register'),
    path('profile/me/', UserProfileViewSet.as_view({'get': 'me', 'put': 'update_me', 'patch': 'update_me'}), name='user-profile'),
    path('seller/me/', SellerProfileViewSet.as_view({'get': 'me', 'put': 'update_me', 'patch': 'update_me'}), name='seller-profile'),
]