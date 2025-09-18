from rest_framework import viewsets, permissions, status, generics
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from django.contrib.auth.models import User

from .models import UserProfile, SellerProfile
from .serializers import (
    UserSerializer, UserProfileSerializer, SellerProfileSerializer,
    UserRegistrationSerializer, SellerRegistrationSerializer
)

class CustomAuthToken(ObtainAuthToken):
    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        token, created = Token.objects.get_or_create(user=user)
        
        # Get user profile data
        user_data = UserSerializer(user).data
        profile_data = UserProfileSerializer(user.profile).data
        
        # Check if user is a seller
        is_seller = False
        seller_data = None
        if hasattr(user, 'seller_profile'):
            is_seller = True
            seller_data = SellerProfileSerializer(user.seller_profile).data
        
        return Response({
            'token': token.key,
            'user': user_data,
            'profile': profile_data,
            'is_seller': is_seller,
            'seller_profile': seller_data
        })

class UserRegistrationView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Create token for the user
        token, created = Token.objects.get_or_create(user=user)
        
        return Response({
            'token': token.key,
            'user': UserSerializer(user).data,
            'profile': UserProfileSerializer(user.profile).data
        }, status=status.HTTP_201_CREATED)

class UserProfileViewSet(viewsets.ModelViewSet):
    queryset = UserProfile.objects.all()
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        # Users can only view their own profile
        return UserProfile.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        profile = request.user.profile
        serializer = self.get_serializer(profile)
        return Response(serializer.data)
    
    @action(detail=False, methods=['put', 'patch'])
    def update_me(self, request):
        profile = request.user.profile
        serializer = self.get_serializer(profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

class SellerProfileViewSet(viewsets.ModelViewSet):
    queryset = SellerProfile.objects.all()
    serializer_class = SellerProfileSerializer
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]
    
    def get_queryset(self):
        if self.action in ['update', 'partial_update', 'destroy']:
            # Sellers can only update their own profile
            return SellerProfile.objects.filter(user=self.request.user)
        return SellerProfile.objects.all()
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def register(self, request):
        # Check if user already has a seller profile
        if hasattr(request.user, 'seller_profile'):
            return Response({"detail": "You already have a seller profile."}, 
                            status=status.HTTP_400_BAD_REQUEST)
        
        serializer = SellerRegistrationSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        seller_profile = serializer.save()
        
        return Response(SellerProfileSerializer(seller_profile).data, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def me(self, request):
        # Check if user has a seller profile
        if not hasattr(request.user, 'seller_profile'):
            return Response({"detail": "You do not have a seller profile."}, 
                            status=status.HTTP_404_NOT_FOUND)
        
        serializer = self.get_serializer(request.user.seller_profile)
        return Response(serializer.data)
    
    @action(detail=False, methods=['put', 'patch'], permission_classes=[permissions.IsAuthenticated])
    def update_me(self, request):
        # Check if user has a seller profile
        if not hasattr(request.user, 'seller_profile'):
            return Response({"detail": "You do not have a seller profile."}, 
                            status=status.HTTP_404_NOT_FOUND)
        
        serializer = self.get_serializer(request.user.seller_profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
