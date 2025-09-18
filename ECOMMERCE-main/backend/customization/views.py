from rest_framework import viewsets, permissions, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Q

from .models import CustomizationRequest, CustomizationMessage, CustomizationQuote
from .serializers import (
    CustomizationRequestSerializer, 
    CustomizationRequestCreateSerializer,
    CustomizationMessageSerializer, 
    CustomizationQuoteSerializer
)
from products.models import Product
from users.models import SellerProfile

class IsOwnerOrSeller(permissions.BasePermission):
    """Custom permission to only allow owners or sellers of a customization request to view or edit it."""
    
    def has_object_permission(self, request, view, obj):
        # Check if the user is the owner of the customization request
        if obj.user == request.user:
            return True
        
        # Check if the user is the seller of the customization request
        if hasattr(request.user, 'seller_profile') and obj.seller == request.user.seller_profile:
            return True
        
        return False

class CustomizationRequestViewSet(viewsets.ModelViewSet):
    queryset = CustomizationRequest.objects.all()
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrSeller]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['product__name', 'description', 'status']
    ordering_fields = ['created_at', 'updated_at', 'status']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return CustomizationRequestCreateSerializer
        return CustomizationRequestSerializer
    
    def get_queryset(self):
        user = self.request.user
        
        # If the user is a seller, show customization requests for their products
        if hasattr(user, 'seller_profile'):
            return CustomizationRequest.objects.filter(seller=user.seller_profile)
        
        # Otherwise, show the user's own customization requests
        return CustomizationRequest.objects.filter(user=user)
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        customization_request = self.get_object()
        
        # Only sellers can approve customization requests
        if not hasattr(request.user, 'seller_profile') or customization_request.seller != request.user.seller_profile:
            return Response({"detail": "Only the seller can approve this request."}, 
                            status=status.HTTP_403_FORBIDDEN)
        
        if customization_request.status != 'pending':
            return Response({"detail": "This request is not in pending status."}, 
                            status=status.HTTP_400_BAD_REQUEST)
        
        customization_request.status = 'approved'
        customization_request.save()
        
        serializer = self.get_serializer(customization_request)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        customization_request = self.get_object()
        
        # Only sellers can reject customization requests
        if not hasattr(request.user, 'seller_profile') or customization_request.seller != request.user.seller_profile:
            return Response({"detail": "Only the seller can reject this request."}, 
                            status=status.HTTP_403_FORBIDDEN)
        
        if customization_request.status != 'pending':
            return Response({"detail": "This request is not in pending status."}, 
                            status=status.HTTP_400_BAD_REQUEST)
        
        customization_request.status = 'rejected'
        customization_request.save()
        
        serializer = self.get_serializer(customization_request)
        return Response(serializer.data)

class CustomizationMessageViewSet(viewsets.ModelViewSet):
    queryset = CustomizationMessage.objects.all()
    serializer_class = CustomizationMessageSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        
        # Get the customization request ID from the URL
        customization_request_id = self.kwargs.get('customization_request_pk')
        
        if customization_request_id:
            customization_request = get_object_or_404(CustomizationRequest, id=customization_request_id)
            
            # Check if the user is the owner or seller of the customization request
            if customization_request.user == user or \
               (hasattr(user, 'seller_profile') and customization_request.seller == user.seller_profile):
                return CustomizationMessage.objects.filter(customization_request=customization_request)
        
        # If no customization request ID is provided or the user is not authorized,
        # return messages for all customization requests the user is involved in
        if hasattr(user, 'seller_profile'):
            seller_requests = CustomizationRequest.objects.filter(seller=user.seller_profile)
            return CustomizationMessage.objects.filter(customization_request__in=seller_requests)
        
        user_requests = CustomizationRequest.objects.filter(user=user)
        return CustomizationMessage.objects.filter(customization_request__in=user_requests)
    
    def perform_create(self, serializer):
        customization_request_id = self.kwargs.get('customization_request_pk')
        customization_request = get_object_or_404(CustomizationRequest, id=customization_request_id)
        
        # Check if the user is the owner or seller of the customization request
        user = self.request.user
        if customization_request.user != user and \
           (not hasattr(user, 'seller_profile') or customization_request.seller != user.seller_profile):
            raise permissions.PermissionDenied("You are not authorized to send messages for this customization request.")
        
        serializer.save(customization_request=customization_request, sender=user)

class CustomizationQuoteViewSet(viewsets.ModelViewSet):
    queryset = CustomizationQuote.objects.all()
    serializer_class = CustomizationQuoteSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        
        # Get the customization request ID from the URL
        customization_request_id = self.kwargs.get('customization_request_pk')
        
        if customization_request_id:
            customization_request = get_object_or_404(CustomizationRequest, id=customization_request_id)
            
            # Check if the user is the owner or seller of the customization request
            if customization_request.user == user or \
               (hasattr(user, 'seller_profile') and customization_request.seller == user.seller_profile):
                return CustomizationQuote.objects.filter(customization_request=customization_request)
        
        # If no customization request ID is provided or the user is not authorized,
        # return quotes for all customization requests the user is involved in
        if hasattr(user, 'seller_profile'):
            seller_requests = CustomizationRequest.objects.filter(seller=user.seller_profile)
            return CustomizationQuote.objects.filter(customization_request__in=seller_requests)
        
        user_requests = CustomizationRequest.objects.filter(user=user)
        return CustomizationQuote.objects.filter(customization_request__in=user_requests)
    
    def perform_create(self, serializer):
        customization_request_id = self.kwargs.get('customization_request_pk')
        customization_request = get_object_or_404(CustomizationRequest, id=customization_request_id)
        
        # Only sellers can create quotes
        user = self.request.user
        if not hasattr(user, 'seller_profile') or customization_request.seller != user.seller_profile:
            raise permissions.PermissionDenied("Only the seller can create quotes for this customization request.")
        
        serializer.save(customization_request=customization_request)
    
    @action(detail=True, methods=['post'])
    def accept(self, request, pk=None, customization_request_pk=None):
        quote = self.get_object()
        
        # Only the customer can accept quotes
        if quote.customization_request.user != request.user:
            return Response({"detail": "Only the customer can accept this quote."}, 
                            status=status.HTTP_403_FORBIDDEN)
        
        if quote.status != 'pending':
            return Response({"detail": "This quote is not in pending status."}, 
                            status=status.HTTP_400_BAD_REQUEST)
        
        quote.status = 'accepted'
        quote.save()
        
        # Update the customization request status
        customization_request = quote.customization_request
        customization_request.status = 'quoted'
        customization_request.save()
        
        serializer = self.get_serializer(quote)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None, customization_request_pk=None):
        quote = self.get_object()
        
        # Only the customer can reject quotes
        if quote.customization_request.user != request.user:
            return Response({"detail": "Only the customer can reject this quote."}, 
                            status=status.HTTP_403_FORBIDDEN)
        
        if quote.status != 'pending':
            return Response({"detail": "This quote is not in pending status."}, 
                            status=status.HTTP_400_BAD_REQUEST)
        
        quote.status = 'rejected'
        quote.save()
        
        serializer = self.get_serializer(quote)
        return Response(serializer.data)
