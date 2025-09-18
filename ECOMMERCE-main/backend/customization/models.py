from django.db import models
from django.contrib.auth.models import User
from products.models import Product

class CustomizationRequest(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('completed', 'Completed'),
    )
    
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='customization_requests')
    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='customization_requests')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Customization request for {self.product.name} by {self.customer.username}"

class CustomizationMessage(models.Model):
    customization_request = models.ForeignKey(CustomizationRequest, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_customization_messages')
    message = models.TextField()
    attachment = models.FileField(upload_to='customization_attachments/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Message from {self.sender.username} for {self.customization_request.product.name}"
    
    class Meta:
        ordering = ['created_at']

class CustomizationQuote(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    )
    
    customization_request = models.ForeignKey(CustomizationRequest, on_delete=models.CASCADE, related_name='quotes')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    delivery_time = models.PositiveIntegerField(help_text='Delivery time in days')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Quote for {self.customization_request.product.name} - ₹{self.price}"
