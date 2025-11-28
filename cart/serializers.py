from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Cart, CartItem, Coupon, AppliedCoupon
from products.serializers import ProductListSerializer
from products.models import Product


class CartItemSerializer(serializers.ModelSerializer):
    product = ProductListSerializer(read_only=True)
    product_id = serializers.IntegerField(write_only=True)
    effective_price = serializers.ReadOnlyField()
    total_price = serializers.ReadOnlyField()
    savings = serializers.ReadOnlyField()

    class Meta:
        model = CartItem
        fields = [
            'id', 'product', 'product_id', 'quantity', 'effective_price',
            'total_price', 'savings', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']

    def validate_product_id(self, value):
        try:
            from products.models import Product
            product = Product.objects.get(id=value, is_active=True)
        except Product.DoesNotExist:
            raise serializers.ValidationError("Product not found or not active.")
        return value

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError("Quantity must be greater than 0.")
        return value

    def create(self, validated_data):
        user = self.context['request'].user
        product_id = validated_data.pop('product_id')
        product = Product.objects.get(id=product_id)

        # Get or create cart for user
        cart, created = Cart.objects.get_or_create(user=user)

        # Check if product is already in cart
        cart_item, item_created = CartItem.objects.get_or_create(
            cart=cart, product=product, defaults={'quantity': validated_data['quantity']}
        )

        if not item_created:
            # Update quantity if item already exists
            cart_item.quantity += validated_data['quantity']
            cart_item.save()

        return cart_item

    def update(self, instance, validated_data):
        quantity = validated_data.get('quantity', instance.quantity)
        if quantity <= 0:
            instance.delete()
            return instance
        instance.quantity = quantity
        instance.save()
        return instance


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total_items = serializers.ReadOnlyField()
    total_price = serializers.ReadOnlyField()
    subtotal = serializers.ReadOnlyField()
    tax_amount = serializers.ReadOnlyField()
    total_with_tax = serializers.ReadOnlyField()

    class Meta:
        model = Cart
        fields = [
            'id', 'items', 'total_items', 'total_price', 'subtotal',
            'tax_amount', 'total_with_tax', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class CouponSerializer(serializers.ModelSerializer):
    is_valid = serializers.ReadOnlyField()

    class Meta:
        model = Coupon
        fields = [
            'id', 'code', 'description', 'discount_type', 'discount_value',
            'minimum_amount', 'is_valid', 'valid_from', 'valid_until'
        ]
        read_only_fields = ['valid_from', 'valid_until']


class AppliedCouponSerializer(serializers.ModelSerializer):
    coupon = CouponSerializer(read_only=True)
    coupon_code = serializers.CharField(write_only=True)

    class Meta:
        model = AppliedCoupon
        fields = ['id', 'coupon', 'coupon_code', 'discount_amount', 'created_at']
        read_only_fields = ['created_at']

    def validate_coupon_code(self, value):
        try:
            coupon = Coupon.objects.get(code=value.upper())
        except Coupon.DoesNotExist:
            raise serializers.ValidationError("Invalid coupon code.")

        if not coupon.is_valid:
            raise serializers.ValidationError("Coupon is not valid or has expired.")

        return value

    def create(self, validated_data):
        user = self.context['request'].user
        coupon_code = validated_data.pop('coupon_code')
        coupon = Coupon.objects.get(code=coupon_code.upper())

        # Get or create cart for user
        cart, created = Cart.objects.get_or_create(user=user)

        # Check if coupon is already applied
        if AppliedCoupon.objects.filter(cart=cart, coupon=coupon).exists():
            raise serializers.ValidationError("Coupon already applied to this cart.")

        # Calculate discount
        cart_total = cart.total_price
        if cart_total < coupon.minimum_amount:
            raise serializers.ValidationError(
                f"Minimum order amount of ${coupon.minimum_amount} required for this coupon."
            )

        discount_amount = coupon.calculate_discount(cart_total)

        # Create applied coupon
        applied_coupon = AppliedCoupon.objects.create(
            cart=cart, coupon=coupon, discount_amount=discount_amount
        )

        # Use the coupon (increment usage count)
        coupon.use_coupon()

        return applied_coupon


class CartSummarySerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    applied_coupons = AppliedCouponSerializer(many=True, read_only=True)
    total_items = serializers.ReadOnlyField()
    subtotal = serializers.ReadOnlyField()
    total_discount = serializers.SerializerMethodField()
    tax_amount = serializers.ReadOnlyField()
    total_with_tax = serializers.ReadOnlyField()

    class Meta:
        model = Cart
        fields = [
            'id', 'items', 'applied_coupons', 'total_items', 'subtotal',
            'total_discount', 'tax_amount', 'total_with_tax', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']

    def get_total_discount(self, obj):
        total_discount = sum(ac.discount_amount for ac in obj.applied_coupons.all())
        return total_discount