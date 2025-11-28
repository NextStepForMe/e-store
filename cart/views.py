from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Cart, CartItem, Coupon, AppliedCoupon
from .serializers import (
    CartSerializer, CartItemSerializer, CartSummarySerializer,
    CouponSerializer, AppliedCouponSerializer
)


class CartViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        cart, created = Cart.objects.get_or_create(user=self.request.user)
        return cart

    def get_serializer_class(self):
        if self.action == 'summary':
            return CartSummarySerializer
        return CartSerializer

    def list(self, request):
        cart = self.get_queryset()
        serializer = self.get_serializer(cart)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def summary(self, request):
        cart = self.get_queryset()
        serializer = CartSummarySerializer(cart)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def add_item(self, request):
        cart = self.get_queryset()
        serializer = CartItemSerializer(data=request.data, context={'request': request})

        if serializer.is_valid():
            cart_item = serializer.save()
            return Response(
                CartItemSerializer(cart_item, context={'request': request}).data,
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['put', 'patch'])
    def update_item(self, request):
        cart = self.get_queryset()
        product_id = request.data.get('product_id')
        quantity = request.data.get('quantity')

        if not product_id or not quantity:
            return Response(
                {'error': 'product_id and quantity are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            cart_item = cart.items.get(product_id=product_id)
            serializer = CartItemSerializer(
                cart_item,
                data={'quantity': quantity},
                partial=True,
                context={'request': request}
            )

            if serializer.is_valid():
                cart_item = serializer.save()
                return Response(
                    CartItemSerializer(cart_item, context={'request': request}).data
                )
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except CartItem.DoesNotExist:
            return Response(
                {'error': 'Item not found in cart'},
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=False, methods=['delete'])
    def remove_item(self, request):
        cart = self.get_queryset()
        product_id = request.data.get('product_id')

        if not product_id:
            return Response(
                {'error': 'product_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            cart_item = cart.items.get(product_id=product_id)
            cart_item.delete()
            return Response(
                {'message': 'Item removed from cart'},
                status=status.HTTP_204_NO_CONTENT
            )
        except CartItem.DoesNotExist:
            return Response(
                {'error': 'Item not found in cart'},
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=False, methods=['delete'])
    def clear(self, request):
        cart = self.get_queryset()
        cart.items.all().delete()
        return Response(
            {'message': 'Cart cleared'},
            status=status.HTTP_204_NO_CONTENT
        )


class CouponViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Coupon.objects.filter(is_active=True)
    serializer_class = CouponSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['post'])
    def apply(self, request):
        coupon_code = request.data.get('coupon_code')

        try:
            coupon = Coupon.objects.get(code=coupon_code.upper())
        except Coupon.DoesNotExist:
            return Response({'error': 'Invalid coupon code.'}, status=status.HTTP_400_BAD_REQUEST)

        if not coupon.is_valid:
            return Response({'error': 'Coupon is not valid or has expired.'}, status=status.HTTP_400_BAD_REQUEST)

        # Get or create cart for user
        cart, created = Cart.objects.get_or_create(user=request.user)

        # Check if coupon is already applied
        if AppliedCoupon.objects.filter(cart=cart, coupon=coupon).exists():
            return Response({'error': 'Coupon already applied to this cart.'}, status=status.HTTP_400_BAD_REQUEST)

        # Calculate discount
        cart_total = cart.total_price
        if cart_total < coupon.minimum_amount:
            return Response(
                {'error': f'Minimum order amount of ${coupon.minimum_amount} required for this coupon.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        discount_amount = coupon.calculate_discount(cart_total)

        # Create applied coupon
        applied_coupon = AppliedCoupon.objects.create(
            cart=cart, coupon=coupon, discount_amount=discount_amount
        )

        # Use the coupon (increment usage count)
        coupon.use_coupon()

        serializer = AppliedCouponSerializer(applied_coupon)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['delete'])
    def remove(self, request):
        cart, created = Cart.objects.get_or_create(user=request.user)
        coupon_code = request.data.get('coupon_code')

        if not coupon_code:
            return Response(
                {'error': 'coupon_code is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            coupon = Coupon.objects.get(code=coupon_code.upper())
            applied_coupon = AppliedCoupon.objects.get(cart=cart, coupon=coupon)
            applied_coupon.delete()
            return Response(
                {'message': 'Coupon removed'},
                status=status.HTTP_204_NO_CONTENT
            )
        except (Coupon.DoesNotExist, AppliedCoupon.DoesNotExist):
            return Response(
                {'error': 'Coupon not found or not applied'},
                status=status.HTTP_404_NOT_FOUND
            )
