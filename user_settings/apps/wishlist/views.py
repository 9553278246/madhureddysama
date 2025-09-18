from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from .models import Wishlist
from .serializers import WishlistSerializer, WishlistAddSerializer

class WishlistViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Prevent swagger/docs from crashing
        if getattr(self, "swagger_fake_view", False):
            return Wishlist.objects.none()

        if self.request.user.is_authenticated:
            return Wishlist.objects.filter(user=self.request.user).select_related("product")
        return Wishlist.objects.none()

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return WishlistAddSerializer
        return WishlistSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        wishlist_item, created = Wishlist.objects.get_or_create(
            user=request.user,
            product=serializer.validated_data['product']
        )

        if not created:
            return Response({"detail": "Product already in wishlist."}, status=status.HTTP_400_BAD_REQUEST)

        return Response(WishlistSerializer(wishlist_item).data, status=status.HTTP_201_CREATED)
