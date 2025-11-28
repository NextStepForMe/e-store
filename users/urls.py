from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import UserViewSet, UserAddressViewSet, UserPaymentMethodViewSet, UserActivityViewSet, dashboard
from . import authentication
from .models import UserProfile, UserAddress, UserPaymentMethod, UserActivity

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')
router.register(r'addresses', UserAddressViewSet, basename='useraddress')
router.register(r'payment-methods', UserPaymentMethodViewSet, basename='userpaymentmethod')
router.register(r'activities', UserActivityViewSet, basename='useractivity')

urlpatterns = [
    path('', include(router.urls)),
    path('dashboard/', dashboard),
    path('auth/register/', authentication.register_view),
    path('auth/login/', authentication.login_view),
]