from django.contrib import admin
from .models import Address

@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'address_type', 'city', 'country', 'created_at')
    list_filter = ('address_type', 'is_default', 'country', 'created_at')
    search_fields = ('name', 'user__email', 'address_line1', 'city','postal_code', 'state', 'country')
    ordering = ('created_at',)