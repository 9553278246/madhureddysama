from django.db import models
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
import uuid


# ------------------------
# Password Manager
# ------------------------
class Password(models.Model):
    user = models.CharField(max_length=100)
    site = models.CharField(max_length=100)
    password = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.user} - {self.site}"


# ------------------------
# Password Reset Requests
# ------------------------
class PasswordResetRequest(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="password_resets"
    )
    token = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)  # ✅ UUID instead of CharField
    created_at = models.DateTimeField(auto_now_add=True)  # ✅ auto timestamp
    is_used = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Password Reset Request"
        verbose_name_plural = "Password Reset Requests"

    def is_expired(self):
        """Check if the reset token has expired (valid for 1 hour)."""
        return self.created_at < timezone.now() - timedelta(hours=1)

    def __str__(self):
        return f"Password reset for {self.user.email}"
