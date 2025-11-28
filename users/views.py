from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth import get_user_model
from .models import UserProfile, UserAddress, UserPaymentMethod, UserActivity
from .serializers import (
    UserRegistrationSerializer, UserProfileSerializer, UserUpdateSerializer,
    PasswordChangeSerializer, UserAddressSerializer, UserPaymentMethodSerializer,
    UserActivitySerializer, UserSerializer
)

User = get_user_model()


class UserViewSet(viewsets.ModelViewSet):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return User.objects.filter(id=self.request.user.id)

    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def register(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            # Create user profile automatically through signals
            return Response(
                {
                    'message': 'User registered successfully',
                    'user': UserSerializer(user).data
                },
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def profile(self, request):
        profile = request.user.profile
        serializer = UserProfileSerializer(profile, context={'request': request})
        return Response(serializer.data)

    @action(detail=False, methods=['put', 'patch'])
    def update_profile(self, request):
        profile = request.user.profile
        serializer = UserUpdateSerializer(
            profile, data=request.data, partial=True, context={'request': request}
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'])
    def change_password(self, request):
        serializer = PasswordChangeSerializer(
            data=request.data, context={'request': request}
        )
        if serializer.is_valid():
            serializer.save()
            return Response(
                {'message': 'Password changed successfully'},
                status=status.HTTP_200_OK
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserAddressViewSet(viewsets.ModelViewSet):
    serializer_class = UserAddressSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return UserAddress.objects.filter(user=self.request.user)


class UserPaymentMethodViewSet(viewsets.ModelViewSet):
    serializer_class = UserPaymentMethodSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return UserPaymentMethod.objects.filter(user=self.request.user)

    @action(detail=False, methods=['get'])
    def default(self, request):
        default_method = self.get_queryset().filter(is_default=True).first()
        if default_method:
            serializer = self.get_serializer(default_method)
            return Response(serializer.data)
        return Response(
            {'error': 'No default payment method found'},
            status=status.HTTP_404_NOT_FOUND
        )


class UserActivityViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = UserActivitySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return UserActivity.objects.filter(user=self.request.user)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard(request):
    """User dashboard with summary information"""
    user = request.user

    # Get recent orders
    from orders.models import Order
    recent_orders = Order.objects.filter(user=user).order_by('-created_at')[:5]

    # Get cart information
    from cart.models import Cart
    cart, created = Cart.objects.get_or_create(user=user)
    cart_items_count = cart.total_items

    # Get wishlist count
    from products.models import Wishlist
    wishlist_count = Wishlist.objects.filter(user=user).count()

    # Get order summary
    orders = Order.objects.filter(user=user)
    order_summary = {
        'total_orders': orders.count(),
        'pending_orders': orders.filter(status='pending').count(),
        'delivered_orders': orders.filter(status='delivered').count(),
        'total_spent': sum(order.total_amount for order in orders.filter(status='delivered'))
    }

    dashboard_data = {
        'user': UserSerializer(user).data,
        'order_summary': order_summary,
        'cart_items_count': cart_items_count,
        'wishlist_count': wishlist_count,
        'recent_orders': [
            {
                'id': order.id,
                'order_number': order.order_number,
                'status': order.status,
                'total_amount': order.total_amount,
                'created_at': order.created_at
            }
            for order in recent_orders
        ]
    }

    return Response(dashboard_data)
