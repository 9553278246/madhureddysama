from django.shortcuts import get_object_or_404
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Cart, CartItem, Order, OrderItem, OrderTracking
from products.models import Product, ProductVariant
from customization.models import CustomizationRequest
from .serializers import CartSerializer, CartItemSerializer, OrderSerializer, OrderItemSerializer, OrderTrackingSerializer

class CartViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CartSerializer
    
    def get_queryset(self):
        return Cart.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        # Check if user already has a cart
        if Cart.objects.filter(user=self.request.user).exists():
            return Response({"error": "User already has a cart"}, status=status.HTTP_400_BAD_REQUEST)
        serializer.save(user=self.request.user)
    
    @action(detail=False, methods=['get'])
    def my_cart(self, request):
        cart, created = Cart.objects.get_or_create(user=request.user)
        serializer = self.get_serializer(cart)
        return Response(serializer.data)

class CartItemViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CartItemSerializer
    
    def get_queryset(self):
        return CartItem.objects.filter(cart__user=self.request.user)
    
    def perform_create(self, serializer):
        cart, created = Cart.objects.get_or_create(user=self.request.user)
        product_id = self.request.data.get('product')
        variant_id = self.request.data.get('variant')
        customization_id = self.request.data.get('customization_request')
        quantity = int(self.request.data.get('quantity', 1))
        
        # Check if item already exists in cart
        existing_item = CartItem.objects.filter(
            cart=cart,
            product_id=product_id,
            variant_id=variant_id,
            customization_request_id=customization_id
        ).first()
        
        if existing_item:
            existing_item.quantity += quantity
            existing_item.save()
            serializer = self.get_serializer(existing_item)
            return Response(serializer.data)
        
        serializer.save(cart=cart)

class OrderViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = OrderSerializer
    
    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        order = self.get_object()
        status = request.data.get('status')
        description = request.data.get('description', '')
        
        if status not in dict(Order.STATUS_CHOICES).keys():
            return Response({"error": "Invalid status"}, status=status.HTTP_400_BAD_REQUEST)
        
        order.status = status
        order.save()
        
        # Create tracking update
        OrderTracking.objects.create(
            order=order,
            status=status,
            description=description
        )
        
        return Response({"success": "Order status updated"}, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['get'])
    def tracking(self, request, pk=None):
        order = self.get_object()
        tracking_updates = order.tracking_updates.all()
        serializer = OrderTrackingSerializer(tracking_updates, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def checkout(self, request):
        # Get user's cart
        try:
            cart = Cart.objects.get(user=request.user)
        except Cart.DoesNotExist:
            return Response({"error": "Cart is empty"}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if cart has items
        if cart.items.count() == 0:
            return Response({"error": "Cart is empty"}, status=status.HTTP_400_BAD_REQUEST)
        
        # Create order
        shipping_address = request.data.get('shipping_address')
        phone_number = request.data.get('phone_number')
        payment_method = request.data.get('payment_method')
        
        if not shipping_address or not phone_number or not payment_method:
            return Response({"error": "Missing required fields"}, status=status.HTTP_400_BAD_REQUEST)
        
        # Calculate total amount
        total_amount = cart.total_price
        
        # Create order
        order = Order.objects.create(
            user=request.user,
            total_amount=total_amount,
            shipping_address=shipping_address,
            phone_number=phone_number,
            payment_method=payment_method,
            payment_status=payment_method != 'cod'  # Mark as paid if not COD
        )
        
        # Create order items
        for cart_item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=cart_item.product,
                variant=cart_item.variant,
                quantity=cart_item.quantity,
                price=cart_item.total_price,
                customization_request=cart_item.customization_request
            )
        
        # Create initial tracking
        OrderTracking.objects.create(
            order=order,
            status='pending',
            description='Order placed successfully'
        )
        
        # Clear cart
        cart.items.all().delete()
        
        serializer = OrderSerializer(order)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
