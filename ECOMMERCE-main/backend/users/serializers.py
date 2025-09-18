from rest_framework import serializers
from django.contrib.auth.models import User
from .models import UserProfile, SellerProfile

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']
        read_only_fields = ['id']

class UserProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = UserProfile
        fields = ['id', 'user', 'user_type', 'phone_number', 'profile_picture', 
                 'address', 'latitude', 'longitude']
        read_only_fields = ['id']

class SellerProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    distance = serializers.SerializerMethodField(read_only=True)
    
    class Meta:
        model = SellerProfile
        fields = ['id', 'user', 'shop_name', 'shop_address', 'shop_latitude', 
                 'shop_longitude', 'shop_description', 'email', 'phone_number', 
                 'whatsapp_number', 'distance']
        read_only_fields = ['id']
    
    def get_distance(self, obj):
        # Get the user's location from the request context
        request = self.context.get('request')
        if request and request.user.is_authenticated and hasattr(request.user, 'profile'):
            user_profile = request.user.profile
            if user_profile.latitude and user_profile.longitude:
                # Calculate distance using Haversine formula
                from math import radians, cos, sin, asin, sqrt
                
                # Convert latitude and longitude from degrees to radians
                lat1, lon1 = radians(user_profile.latitude), radians(user_profile.longitude)
                lat2, lon2 = radians(obj.shop_latitude), radians(obj.shop_longitude)
                
                # Haversine formula
                dlon = lon2 - lon1
                dlat = lat2 - lat1
                a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
                c = 2 * asin(sqrt(a))
                r = 6371  # Radius of earth in kilometers
                
                # Return distance in kilometers
                return round(c * r, 2)
        return None

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)
    user_type = serializers.ChoiceField(choices=UserProfile.USER_TYPE_CHOICES)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'confirm_password', 'first_name', 'last_name', 'user_type']
    
    def validate(self, data):
        if data['password'] != data['confirm_password']:
            raise serializers.ValidationError({"confirm_password": "Passwords do not match."})
        return data
    
    def create(self, validated_data):
        user_type = validated_data.pop('user_type')
        validated_data.pop('confirm_password')
        
        user = User.objects.create_user(**validated_data)
        
        # Update the user's profile
        user.profile.user_type = user_type
        user.profile.save()
        
        return user

class SellerRegistrationSerializer(serializers.Serializer):
    shop_name = serializers.CharField(max_length=100)
    shop_address = serializers.CharField()
    shop_latitude = serializers.FloatField()
    shop_longitude = serializers.FloatField()
    shop_description = serializers.CharField(required=False, allow_blank=True)
    email = serializers.EmailField()
    phone_number = serializers.CharField(max_length=15)
    whatsapp_number = serializers.CharField(max_length=15, required=False, allow_blank=True)
    
    def create(self, validated_data):
        user = self.context['request'].user
        
        # Update user profile to be a seller
        user.profile.user_type = 'seller'
        user.profile.save()
        
        # Create seller profile
        seller_profile = SellerProfile.objects.create(
            user=user,
            **validated_data
        )
        
        return seller_profile