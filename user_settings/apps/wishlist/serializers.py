from rest_framework import serializers
from .models import Wishlist
from user_settings.apps.products.serializers import ProductSerializer


class WishlistSerializer(serializers.ModelSerializer):
    """
    Serializer for viewing wishlist items with full product details.
    """
    product = ProductSerializer(read_only=True)

    class Meta:
        model = Wishlist
        fields = ['id', 'product', 'created_at']


class WishlistAddSerializer(serializers.ModelSerializer):
    """
    Serializer for adding a product to the wishlist (only product ID needed).
    """
    class Meta:
        model = Wishlist
        fields = ['product']
