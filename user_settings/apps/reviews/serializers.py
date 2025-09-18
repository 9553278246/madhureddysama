from rest_framework import serializers
from .models import Review

class ReviewSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.name', read_only=True)
    
    class Meta:
        model = Review
        fields = ['id', 'product_id', 'product_name', 'rating', 'comment', 
                 'created_at', 'updated_at', 'user_name']
        read_only_fields = ['id', 'created_at', 'updated_at', 'user_name']