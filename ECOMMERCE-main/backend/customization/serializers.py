from rest_framework import serializers
from django.contrib.auth.models import User
from .models import CustomizationRequest, CustomizationMessage, CustomizationQuote
from users.models import SellerProfile

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']

class SellerProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = SellerProfile
        fields = ['id', 'user', 'shop_name', 'shop_address', 'shop_latitude', 'shop_longitude', 
                 'email', 'phone_number', 'whatsapp_number']

class CustomizationMessageSerializer(serializers.ModelSerializer):
    sender = UserSerializer(read_only=True)
    
    class Meta:
        model = CustomizationMessage
        fields = ['id', 'customization_request', 'sender', 'message', 'attachment', 
                 'is_read', 'created_at']
        read_only_fields = ['created_at', 'is_read']
    
    def create(self, validated_data):
        # Set the sender to the current user
        validated_data['sender'] = self.context['request'].user
        return super().create(validated_data)

class CustomizationQuoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomizationQuote
        fields = ['id', 'customization_request', 'price', 'delivery_time', 
                 'status', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']

class CustomizationRequestSerializer(serializers.ModelSerializer):
    messages = CustomizationMessageSerializer(many=True, read_only=True)
    quotes = CustomizationQuoteSerializer(many=True, read_only=True)
    user = UserSerializer(read_only=True)
    seller = SellerProfileSerializer(read_only=True)
    
    class Meta:
        model = CustomizationRequest
        fields = ['id', 'product', 'user', 'seller', 'status', 'description', 
                 'created_at', 'updated_at', 'messages', 'quotes']
        read_only_fields = ['created_at', 'updated_at', 'status']
    
    def create(self, validated_data):
        # Set the user to the current user
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)

class CustomizationRequestCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomizationRequest
        fields = ['id', 'product', 'seller', 'description']
    
    def create(self, validated_data):
        # Set the user to the current user
        validated_data['user'] = self.context['request'].user
        # Set initial status
        validated_data['status'] = 'pending'
        return super().create(validated_data)