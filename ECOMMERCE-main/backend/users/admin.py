from django.contrib import admin
from .models import UserProfile, SellerProfile

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'user_type', 'phone_number')
    list_filter = ('user_type',)
    search_fields = ('user__username', 'user__email', 'phone_number')

@admin.register(SellerProfile)
class SellerProfileAdmin(admin.ModelAdmin):
    list_display = ('shop_name', 'user', 'email', 'phone_number')
    search_fields = ('shop_name', 'user__username', 'email', 'phone_number')
    list_filter = ('shop_name',)
