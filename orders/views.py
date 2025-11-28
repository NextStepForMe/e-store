from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from .models import Order, OrderItem, ShippingAddress, Payment
from .serializers import (
    OrderListSerializer, OrderDetailSerializer, CreateOrderSerializer,
    OrderStatusUpdateSerializer, ShippingAddressSerializer, PaymentSerializer
)


class OrderViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'payment_method', 'payment_status']
    search_fields = ['order_number', 'shipping_city', 'shipping_state']
    ordering_fields = ['created_at', 'total_amount', 'status']
    ordering = ['-created_at']

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related(
            'items__product', 'payments'
        )

    def get_serializer_class(self):
        if self.action == 'list':
            return OrderListSerializer
        elif self.action == 'create':
            return CreateOrderSerializer
        elif self.action == 'update_status':
            return OrderStatusUpdateSerializer
        return OrderDetailSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        order = serializer.save()
        return Response(
            OrderDetailSerializer(order, context={'request': request}).data,
            status=status.HTTP_201_CREATED
        )

    @action(detail=True, methods=['put'])
    def update_status(self, request, pk=None):
        order = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Only allow certain status transitions
        new_status = serializer.validated_data['status']
        if self._is_valid_status_transition(order.status, new_status):
            order.status = new_status
            order.save()
            return Response(
                OrderDetailSerializer(order, context={'request': request}).data
            )
        return Response(
            {'error': 'Invalid status transition'},
            status=status.HTTP_400_BAD_REQUEST
        )

    def _is_valid_status_transition(self, current_status, new_status):
        valid_transitions = {
            'pending': ['confirmed', 'cancelled'],
            'confirmed': ['processing', 'cancelled'],
            'processing': ['shipping', 'cancelled'],
            'shipping': ['delivered'],
            'delivered': ['refunded'],
            'cancelled': [],
            'refunded': []
        }
        return new_status in valid_transitions.get(current_status, [])

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        order = self.get_object()
        if not order.can_cancel:
            return Response(
                {'error': 'Order cannot be cancelled'},
                status=status.HTTP_400_BAD_REQUEST
            )

        order.status = 'cancelled'
        order.save()

        # Restore stock
        for item in order.items.all():
            item.product.stock_quantity += item.quantity
            item.product.save()

        return Response(
            {'message': 'Order cancelled and stock restored'},
            status=status.HTTP_200_OK
        )

    @action(detail=False, methods=['get'])
    def summary(self, request):
        orders = self.get_queryset()
        summary = {
            'total_orders': orders.count(),
            'pending_orders': orders.filter(status='pending').count(),
            'completed_orders': orders.filter(status='delivered').count(),
            'cancelled_orders': orders.filter(status='cancelled').count(),
            'total_spent': sum(order.total_amount for order in orders.filter(status='delivered'))
        }
        return Response(summary)


class ShippingAddressViewSet(viewsets.ModelViewSet):
    serializer_class = ShippingAddressSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ShippingAddress.objects.filter(user=self.request.user)

    @action(detail=False, methods=['get'])
    def default(self, request):
        default_address = self.get_queryset().filter(is_default=True).first()
        if default_address:
            serializer = self.get_serializer(default_address)
            return Response(serializer.data)
        return Response(
            {'error': 'No default shipping address found'},
            status=status.HTTP_404_NOT_FOUND
        )


class PaymentViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Only show payments for user's orders
        return Payment.objects.filter(order__user=self.request.user).select_related('order')

    @action(detail=False, methods=['post'])
    def process_payment(self, request):
        order_id = request.data.get('order_id')
        payment_method = request.data.get('payment_method')

        if not order_id or not payment_method:
            return Response(
                {'error': 'order_id and payment_method are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            order = Order.objects.get(id=order_id, user=request.user)
            if order.payment_status == 'completed':
                return Response(
                    {'error': 'Payment already completed for this order'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Create payment record (simplified for demo)
            payment = Payment.objects.create(
                order=order,
                payment_method=payment_method,
                amount=order.total_amount,
                status='completed',  # In production, this would be 'pending' initially
                transaction_id=f"TXN-{order.order_number}"
            )

            # Update order payment status
            order.payment_status = 'completed'
            order.status = 'confirmed'  # Move to confirmed status
            order.save()

            return Response(
                PaymentSerializer(payment).data,
                status=status.HTTP_201_CREATED
            )

        except Order.DoesNotExist:
            return Response(
                {'error': 'Order not found'},
                status=status.HTTP_404_NOT_FOUND
            )
