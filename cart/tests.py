from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken
from decimal import Decimal
from .models import Cart, CartItem, Coupon, AppliedCoupon
from products.models import Product, Category

User = get_user_model()


class CartTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.category = Category.objects.create(name='Electronics')
        self.product = Product.objects.create(
            name='Smartphone',
            description='A modern smartphone',
            price=Decimal('699.99'),
            category=self.category,
            sku='PHONE001',
            stock_quantity=50
        )
        self.token = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token.access_token}')

    def test_get_cart(self):
        url = reverse('cart-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_add_to_cart(self):
        url = reverse('cart-add-item')
        data = {'product_id': self.product.pk, 'quantity': 2}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(CartItem.objects.count(), 1)

    def test_update_cart_item(self):
        # Add item first
        cart = Cart.objects.create(user=self.user)
        cart_item = CartItem.objects.create(
            cart=cart, product=self.product, quantity=1
        )

        url = reverse('cart-update-item')
        data = {'product_id': self.product.pk, 'quantity': 3}
        response = self.client.put(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        cart_item.refresh_from_db()
        self.assertEqual(cart_item.quantity, 3)

    def test_remove_from_cart(self):
        # Add item first
        cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=cart, product=self.product, quantity=1)

        url = reverse('cart-remove-item')
        data = {'product_id': self.product.pk}
        response = self.client.delete(url, data)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(CartItem.objects.count(), 0)

    def test_clear_cart(self):
        # Add items first
        cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=cart, product=self.product, quantity=1)

        url = reverse('cart-clear')
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(CartItem.objects.count(), 0)

    def test_cart_summary(self):
        # Add items first
        cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=cart, product=self.product, quantity=2)

        url = reverse('cart-summary')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('total_items', response.data)
        self.assertIn('subtotal', response.data)


class CouponTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        from django.utils import timezone
        self.coupon = Coupon.objects.create(
            code='SAVE10',
            description='Save $10',
            discount_type='fixed',
            discount_value=Decimal('10.00'),
            minimum_amount=Decimal('50.00'),
            valid_from=timezone.now(),
            valid_until=timezone.now() + timezone.timedelta(days=365)
        )
        self.token = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token.access_token}')

    def test_get_coupons(self):
        url = reverse('coupon-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_apply_coupon(self):
        # Create cart with items
        cart = Cart.objects.create(user=self.user)
        category = Category.objects.create(name='Electronics')
        product = Product.objects.create(
            name='Smartphone',
            price=Decimal('100.00'),
            category=category,
            sku='PHONE002'
        )
        CartItem.objects.create(cart=cart, product=product, quantity=1)

        url = reverse('coupon-apply')
        data = {'coupon_code': 'SAVE10'}
        response = self.client.post(url, data)


        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(AppliedCoupon.objects.count(), 1)

    def test_apply_invalid_coupon(self):
        url = reverse('coupon-apply')
        data = {'coupon_code': 'INVALID'}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_remove_coupon(self):
        # Apply coupon first
        cart = Cart.objects.create(user=self.user)
        AppliedCoupon.objects.create(
            cart=cart, coupon=self.coupon, discount_amount=Decimal('10.00')
        )

        url = reverse('coupon-remove')
        data = {'coupon_code': 'SAVE10'}
        response = self.client.delete(url, data)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(AppliedCoupon.objects.count(), 0)
