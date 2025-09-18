from rest_framework import viewsets, permissions
from .models import Order
from .serializers import OrderSerializer


class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Prevents crash during schema generation
        if getattr(self, 'swagger_fake_view', False):
            return Order.objects.none()

        user = self.request.user
        return Order.objects.filter(user=user) if user.is_authenticated else Order.objects.none()
