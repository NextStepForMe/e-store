from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import OrderViewSet, ShippingAddressViewSet, PaymentViewSet
from .models import Order, ShippingAddress, Payment

router = DefaultRouter()
router.register(r'orders', OrderViewSet, basename='order')
router.register(r'shipping-addresses', ShippingAddressViewSet, basename='shippingaddress')
router.register(r'payments', PaymentViewSet, basename='payment')

urlpatterns = [
    path('', include(router.urls)),
]