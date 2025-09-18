from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Address
from .serializers import AddressSerializer


class AddressViewSet(viewsets.ModelViewSet):
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Prevents crash in Swagger schema generation
        if getattr(self, 'swagger_fake_view', False):
            return Address.objects.none()

        user = self.request.user
        return Address.objects.filter(user=user) if user.is_authenticated else Address.objects.none()

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['get'])
    def shipping(self, request):
        addresses = self.get_queryset().filter(address_type='shipping')
        serializer = self.get_serializer(addresses, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def billing(self, request):
        addresses = self.get_queryset().filter(address_type='billing')
        serializer = self.get_serializer(addresses, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def default_shipping(self, request):
        try:
            address = self.get_queryset().get(address_type='shipping', is_default=True)
            serializer = self.get_serializer(address)
            return Response(serializer.data)
        except Address.DoesNotExist:
            return Response({"message": "No default shipping address found"}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=False, methods=['get'])
    def default_billing(self, request):
        try:
            address = self.get_queryset().get(address_type='billing', is_default=True)
            serializer = self.get_serializer(address)
            return Response(serializer.data)
        except Address.DoesNotExist:
            return Response({"message": "No default billing address found"}, status=status.HTTP_404_NOT_FOUND)
