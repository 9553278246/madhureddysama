from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import Voucher
from .serializers import VoucherSerializer, ApplyVoucherSerializer


class VoucherViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = VoucherSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Prevent errors during schema generation
        if getattr(self, 'swagger_fake_view', False):
            return Voucher.objects.none()

        now = timezone.now()
        return Voucher.objects.filter(
            users=self.request.user,
            is_active=True,
            valid_from__lte=now,
            valid_until__gte=now
        )

    @action(detail=False, methods=['post'])
    def apply(self, request):
        """
        Apply a voucher code to an order amount.
        Returns discount details and final amount.
        """
        serializer = ApplyVoucherSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        code = serializer.validated_data['code']
        order_amount = serializer.validated_data['order_amount']
        now = timezone.now()

        try:
            voucher = Voucher.objects.get(
                code=code,
                is_active=True,
                valid_from__lte=now,
                valid_until__gte=now
            )
        except Voucher.DoesNotExist:
            return Response(
                {"error": "Invalid or expired voucher code"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Check if user already used this voucher
        if request.user in voucher.users.all():
            return Response(
                {"error": "You have already used this voucher"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Check usage limit
        if voucher.usage_limit and voucher.used_count >= voucher.usage_limit:
            return Response(
                {"error": "Voucher usage limit reached"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Check minimum purchase
        if order_amount < voucher.min_purchase:
            return Response(
                {"error": f"Minimum purchase amount of {voucher.min_purchase} required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Calculate discount
        if voucher.discount_type == 'percentage':
            discount_amount = (order_amount * voucher.discount_value) / 100
            if voucher.max_discount and discount_amount > voucher.max_discount:
                discount_amount = voucher.max_discount
        else:  # fixed amount
            discount_amount = voucher.discount_value

        final_amount = max(order_amount - discount_amount, 0)

        return Response({
            "voucher": VoucherSerializer(voucher).data,
            "discount_amount": discount_amount,
            "final_amount": final_amount
        })
