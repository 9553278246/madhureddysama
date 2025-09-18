from django.contrib import admin
from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "price", "stock", "created_at")  # show in list view
    search_fields = ("name", "description")  # search bar in admin
    list_filter = ("created_at",)  # add sidebar filter
