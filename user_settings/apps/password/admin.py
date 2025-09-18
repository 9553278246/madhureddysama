from django.contrib import admin
from .models import PasswordResetRequest, Password


# ------------------------
# Password Reset Requests Admin
# ------------------------
@admin.register(PasswordResetRequest)
class PasswordResetRequestAdmin(admin.ModelAdmin):
    list_display = ("user", "token", "created_at", "is_used")
    list_filter = ("is_used", "created_at")
    search_fields = ("user__email", "token")
    ordering = ("-created_at",)


# ------------------------
# Passwords Admin
# ------------------------
@admin.register(Password)
class PasswordAdmin(admin.ModelAdmin):
    list_display = ("user", "site", "password")
    search_fields = ("user", "site")
