from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CartViewSet, CouponViewSet
from .models import Cart, Coupon

router = DefaultRouter()
router.register(r'cart', CartViewSet, basename='cart')
router.register(r'coupons', CouponViewSet, basename='coupon')

urlpatterns = [
    path('', include(router.urls)),
]