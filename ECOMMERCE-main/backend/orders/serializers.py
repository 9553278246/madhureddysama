from rest_framework import serializers
from .models import Cart, CartItem, Order, OrderItem, OrderTracking
from products.models import Product, ProductVariant
from customization.models import CustomizationRequest

class CartItemSerializer(serializers.ModelSerializer):
    product_name = serializers.ReadOnlyField(source='product.name')
    product_image = serializers.ReadOnlyField(source='product.get_main_image')
    variant_name = serializers.ReadOnlyField(source='variant.name', default=None)
    total_price = serializers.ReadOnlyField()
    
    class Meta:
        model = CartItem
        fields = ['id', 'product', 'product_name', 'product_image', 'variant', 
                  'variant_name', 'quantity', 'customization_request', 'total_price']
        read_only_fields = ['id', 'product_name', 'product_image', 'variant_name', 'total_price']

class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total_price = serializers.ReadOnlyField()
    item_count = serializers.ReadOnlyField()
    
    class Meta:
        model = Cart
        fields = ['id', 'user', 'items', 'total_price', 'item_count', 'created_at', 'updated_at']
        read_only_fields = ['id', 'user', 'items', 'total_price', 'item_count', 'created_at', 'updated_at']

class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.ReadOnlyField(source='product.name')
    product_image = serializers.ReadOnlyField(source='product.get_main_image')
    variant_name = serializers.ReadOnlyField(source='variant.name', default=None)
    
    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'product_name', 'product_image', 'variant', 
                  'variant_name', 'quantity', 'price', 'customization_request']
        read_only_fields = ['id', 'product', 'product_name', 'product_image', 
                           'variant', 'variant_name', 'quantity', 'price', 'customization_request']

class OrderTrackingSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderTracking
        fields = ['id', 'order', 'status', 'description', 'timestamp']
        read_only_fields = ['id', 'order', 'timestamp']

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    tracking_updates = OrderTrackingSerializer(many=True, read_only=True)
    username = serializers.ReadOnlyField(source='user.username')
    status_display = serializers.ReadOnlyField(source='get_status_display')
    payment_method_display = serializers.ReadOnlyField(source='get_payment_method_display')
    
    class Meta:
        model = Order
        fields = ['id', 'user', 'username', 'total_amount', 'shipping_address', 'phone_number',
                  'payment_method', 'payment_method_display', 'payment_status', 'status', 
                  'status_display', 'tracking_number', 'items', 'tracking_updates',
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'user', 'username', 'total_amount', 'status_display',
                           'payment_method_display', 'items', 'tracking_updates',
                           'created_at', 'updated_at']