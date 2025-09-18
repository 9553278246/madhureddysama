from rest_framework import serializers
from .models import Voucher
from user_settings.apps.products.serializers import ProductSerializer

class VoucherSerializer(serializers.ModelSerializer):
    is_valid = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Voucher
        fields = ['id', 'code', 'discount_type', 'discount_value', 'min_purchase', 
                 'max_discount', 'valid_from', 'valid_until', 'is_active', 'is_valid']
        read_only_fields = ['id']

class ApplyVoucherSerializer(serializers.Serializer):
    code = serializers.CharField(max_length=50)
    order_amount = serializers.DecimalField(max_digits=10, decimal_places=2)