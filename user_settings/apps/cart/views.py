from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from .models import CartItem
from .serializers import CartItemSerializer, CartAddSerializer

class CartViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Prevent swagger/docs from crashing
        if getattr(self, "swagger_fake_view", False):
            return CartItem.objects.none()

        if self.request.user.is_authenticated:
            return CartItem.objects.filter(user=self.request.user).select_related("product")
        return CartItem.objects.none()

    def get_serializer_class(self):
        if self.action in ["create", "update", "partial_update"]:
            return CartAddSerializer
        return CartItemSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product = serializer.validated_data["product"]

        cart_item, created = CartItem.objects.get_or_create(
            user=request.user,
            product=product,
            defaults={"quantity": serializer.validated_data.get("quantity", 1)}
        )

        if not created:
            cart_item.quantity += serializer.validated_data.get("quantity", 1)
            cart_item.save()

        return Response(CartItemSerializer(cart_item).data, status=status.HTTP_201_CREATED)
