from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Order, OrderItem, ShippingAddress, Payment
from products.serializers import ProductListSerializer
from cart.models import Cart, CartItem


class ShippingAddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShippingAddress
        fields = [
            'id', 'address_type', 'address', 'city', 'state', 'postal_code',
            'country', 'phone', 'is_default', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']

    def create(self, validated_data):
        user = self.context['request'].user
        validated_data['user'] = user
        return super().create(validated_data)


class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductListSerializer(read_only=True)
    effective_price = serializers.ReadOnlyField()
    total_price = serializers.ReadOnlyField()

    class Meta:
        model = OrderItem
        fields = [
            'id', 'product', 'quantity', 'price', 'discount_price',
            'effective_price', 'total_price'
        ]


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = [
            'id', 'payment_method', 'amount', 'status', 'transaction_id',
            'gateway_response', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at', 'gateway_response']


class OrderListSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    payment_method_display = serializers.CharField(source='get_payment_method_display', read_only=True)
    items_count = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            'id', 'user', 'order_number', 'status', 'status_display',
            'payment_method', 'payment_method_display', 'payment_status',
            'total_amount', 'items_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['order_number', 'created_at', 'updated_at']

    def get_items_count(self, obj):
        return obj.items.count()


class OrderDetailSerializer(OrderListSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    payments = PaymentSerializer(many=True, read_only=True)
    can_cancel = serializers.ReadOnlyField()
    can_return = serializers.ReadOnlyField()

    class Meta(OrderListSerializer.Meta):
        fields = OrderListSerializer.Meta.fields + [
            'shipping_address', 'shipping_city', 'shipping_state',
            'shipping_postal_code', 'shipping_country', 'shipping_phone',
            'subtotal', 'tax_amount', 'shipping_cost', 'discount_amount',
            'total_amount', 'shipped_date', 'delivered_date', 'items',
            'payments', 'can_cancel', 'can_return'
        ]


class CreateOrderSerializer(serializers.ModelSerializer):
    shipping_address_id = serializers.IntegerField(write_only=True)
    payment_method = serializers.ChoiceField(choices=Order.PAYMENT_CHOICES)
    items = serializers.ListField(
        child=serializers.DictField(),
        write_only=True,
        required=False
    )

    class Meta:
        model = Order
        fields = [
            'shipping_address_id', 'payment_method', 'items',
            'subtotal', 'tax_amount', 'shipping_cost', 'discount_amount', 'total_amount'
        ]

    def validate_shipping_address_id(self, value):
        try:
            shipping_address = ShippingAddress.objects.get(id=value, user=self.context['request'].user)
        except ShippingAddress.DoesNotExist:
            raise serializers.ValidationError("Shipping address not found.")
        return value

    def validate_items(self, value):
        if not value:
            # If no items provided, use cart items
            return None

        for item in value:
            if 'product_id' not in item or 'quantity' not in item:
                raise serializers.ValidationError("Each item must have product_id and quantity.")

            try:
                from products.models import Product
                product = Product.objects.get(id=item['product_id'], is_active=True)

                if item['quantity'] <= 0:
                    raise serializers.ValidationError("Quantity must be greater than 0.")

                if product.stock_quantity < item['quantity']:
                    raise serializers.ValidationError(
                        f"Insufficient stock for {product.name}. Available: {product.stock_quantity}"
                    )

            except Product.DoesNotExist:
                raise serializers.ValidationError(f"Product with ID {item['product_id']} not found.")

        return value

    def create(self, validated_data):
        user = self.context['request'].user
        shipping_address_id = validated_data.pop('shipping_address_id')
        payment_method = validated_data.pop('payment_method')
        items_data = validated_data.pop('items', None)

        # Get shipping address
        shipping_address = ShippingAddress.objects.get(id=shipping_address_id)

        # Generate order number
        import uuid
        order_number = f"ORD-{uuid.uuid4().hex[:12].upper()}"

        # Create order
        order = Order.objects.create(
            user=user,
            order_number=order_number,
            payment_method=payment_method,
            shipping_address=shipping_address.address,
            shipping_city=shipping_address.city,
            shipping_state=shipping_address.state,
            shipping_postal_code=shipping_address.postal_code,
            shipping_country=shipping_address.country,
            shipping_phone=shipping_address.phone,
            **validated_data
        )

        # Add items to order
        if items_data:
            # Use provided items
            for item_data in items_data:
                from products.models import Product
                product = Product.objects.get(id=item_data['product_id'])

                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=item_data['quantity'],
                    price=product.price,
                    discount_price=product.discount_price
                )

                # Update stock
                product.stock_quantity -= item_data['quantity']
                product.save()
        else:
            # Use cart items
            cart = Cart.objects.filter(user=user).first()
            if cart and cart.items.exists():
                for cart_item in cart.items.all():
                    OrderItem.objects.create(
                        order=order,
                        product=cart_item.product,
                        quantity=cart_item.quantity,
                        price=cart_item.product.price,
                        discount_price=cart_item.product.discount_price
                    )

                    # Update stock
                    cart_item.product.stock_quantity -= cart_item.quantity
                    cart_item.product.save()

                # Clear cart
                cart.items.all().delete()

        return order


class OrderStatusUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ['status']

    def validate_status(self, value):
        valid_statuses = [choice[0] for choice in Order.STATUS_CHOICES]
        if value not in valid_statuses:
            raise serializers.ValidationError("Invalid status.")
        return value