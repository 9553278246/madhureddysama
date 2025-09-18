from rest_framework import serializers
from .models import Order, OrderItem
from user_settings.apps.addresses.serializers import AddressSerializer

class OrderItemSerializer(serializers.ModelSerializer):
    total_price = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    
    class Meta:
        model = OrderItem
        fields = ['id', 'product_name', 'product_id', 'quantity', 'price', 'total_price']
        read_only_fields = ['id']

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    shipping_address = AddressSerializer(read_only=True)
    billing_address = AddressSerializer(read_only=True)
    
    class Meta:
        model = Order
        fields = ['id', 'order_number', 'shipping_address', 'billing_address', 
                 'total_amount', 'status', 'created_at', 'items']
        read_only_fields = ['id', 'order_number', 'created_at']