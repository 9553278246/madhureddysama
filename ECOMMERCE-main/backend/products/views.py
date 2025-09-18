from rest_framework import viewsets, permissions, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from .models import Product, ProductImage, ProductVariant, Review, Category
from .serializers import ProductSerializer, ProductDetailSerializer, ProductImageSerializer, ProductVariantSerializer, ReviewSerializer, CategorySerializer
from customization.models import CustomizationRequest
from customization.serializers import CustomizationRequestCreateSerializer

class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['name']

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.filter(is_available=True)
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description', 'category__name', 'seller__shop_name']
    ordering_fields = ['price', 'created_at', 'discount_percentage']
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ProductDetailSerializer
        return ProductSerializer
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]
    
    def perform_create(self, serializer):
        # Ensure the user has a seller profile
        if not hasattr(self.request.user, 'seller_profile'):
            raise permissions.PermissionDenied("You must be a seller to create products.")
        serializer.save(seller=self.request.user.seller_profile)
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def request_customization(self, request, pk=None):
        product = self.get_object()
        
        # Check if the product is customizable
        if not product.is_customizable:
            return Response({"detail": "This product is not customizable."}, 
                            status=status.HTTP_400_BAD_REQUEST)
        
        # Create a customization request
        serializer = CustomizationRequestCreateSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(
                user=request.user,
                product=product,
                seller=product.seller,
                status='pending'
            )
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'])
    def reviews(self, request, pk=None):
        product = self.get_object()
        reviews = product.reviews.all()
        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def add_review(self, request, pk=None):
        product = self.get_object()
        
        # Check if the user has already reviewed this product
        if product.reviews.filter(user=request.user).exists():
            return Response({"detail": "You have already reviewed this product."}, 
                            status=status.HTTP_400_BAD_REQUEST)
        
        serializer = ReviewSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user, product=product)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ProductVariantViewSet(viewsets.ModelViewSet):
    queryset = ProductVariant.objects.all()
    serializer_class = ProductVariantSerializer
    
    def get_queryset(self):
        product_id = self.kwargs.get('product_pk')
        if product_id:
            return ProductVariant.objects.filter(product_id=product_id)
        return ProductVariant.objects.none()
    
    def perform_create(self, serializer):
        product_id = self.kwargs.get('product_pk')
        product = get_object_or_404(Product, id=product_id)
        
        # Ensure the user is the seller of the product
        if not hasattr(self.request.user, 'seller_profile') or product.seller != self.request.user.seller_profile:
            raise permissions.PermissionDenied("You must be the seller of this product to add variants.")
        
        serializer.save(product=product)

class ProductImageViewSet(viewsets.ModelViewSet):
    queryset = ProductImage.objects.all()
    serializer_class = ProductImageSerializer
    
    def get_queryset(self):
        product_id = self.kwargs.get('product_pk')
        if product_id:
            return ProductImage.objects.filter(product_id=product_id)
        return ProductImage.objects.none()
    
    def perform_create(self, serializer):
        product_id = self.kwargs.get('product_pk')
        product = get_object_or_404(Product, id=product_id)
        
        # Ensure the user is the seller of the product
        if not hasattr(self.request.user, 'seller_profile') or product.seller != self.request.user.seller_profile:
            raise permissions.PermissionDenied("You must be the seller of this product to add images.")
        
        serializer.save(product=product)
