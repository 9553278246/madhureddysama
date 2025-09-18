from django.contrib import admin
from .models import Wishlist


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "product", "created_at")  # show in list view
    search_fields = ("user__email", "product__name")  # allow search by user or product
    list_filter = ("created_at",)  # filter by date
