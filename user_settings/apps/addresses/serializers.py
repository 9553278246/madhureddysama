from rest_framework import serializers
from .models import Address

class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = ['id', 'address_type', 'name', 'address_line1', 'address_line2', 
                 'city', 'state', 'postal_code', 'country', 'phone', 'is_default']
        read_only_fields = ['id']