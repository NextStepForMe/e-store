from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken
from .models import Category, Product, ProductImage, Review, Wishlist

User = get_user_model()


class CategoryTests(APITestCase):
    def setUp(self):
        self.category_data = {
            'name': 'Electronics',
            'description': 'Electronic devices and gadgets'
        }
        self.category = Category.objects.create(**self.category_data)

    def test_get_categories(self):
        url = reverse('category-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_get_category_detail(self):
        url = reverse('category-detail', kwargs={'pk': self.category.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], self.category.name)


class ProductTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.category = Category.objects.create(
            name='Electronics',
            description='Electronic devices'
        )
        self.product_data = {
            'name': 'Smartphone',
            'description': 'A modern smartphone',
            'price': '699.99',
            'category': self.category,
            'brand': 'TechBrand',
            'sku': 'PHONE001',
            'stock_quantity': 50
        }
        self.product = Product.objects.create(**self.product_data)

        # For creation test, use different SKU
        self.product_data_for_creation = {
            'name': 'Laptop',
            'description': 'A modern laptop',
            'price': '999.99',
            'category': self.category,
            'brand': 'TechBrand',
            'sku': 'LAPTOP001',
            'stock_quantity': 30
        }
        self.token = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token.access_token}')

    def test_get_products(self):
        url = reverse('product-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_get_product_detail(self):
        url = reverse('product-detail', kwargs={'pk': self.product.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], self.product.name)

    def test_create_product_authenticated(self):
        url = reverse('product-list')
        # Use category ID for API payload
        product_data = self.product_data_for_creation.copy()
        product_data['category'] = self.category.pk
        response = self.client.post(url, product_data)


        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_product_unauthenticated(self):
        self.client.credentials()  # Remove authentication
        url = reverse('product-list')
        response = self.client.post(url, self.product_data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_filter_by_category(self):
        url = reverse('product-list') + f'?category={self.category.pk}'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_search_products(self):
        url = reverse('product-list') + '?search=Smartphone'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_featured_products(self):
        self.product.is_featured = True
        self.product.save()
        url = reverse('product-featured')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_deals_products(self):
        self.product.discount_price = '599.99'
        self.product.save()
        url = reverse('product-deals')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)


class ReviewTests(APITestCase):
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
            price='699.99',
            category=self.category,
            sku='PHONE001',
            stock_quantity=50
        )
        self.review_data = {
            'rating': 5,
            'title': 'Great product',
            'comment': 'Really enjoyed this product!'
        }
        self.token = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token.access_token}')

    def test_add_review_authenticated(self):
        url = reverse('product-add-review', kwargs={'pk': self.product.pk})
        response = self.client.post(url, self.review_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Review.objects.count(), 1)

    def test_add_review_unauthenticated(self):
        self.client.credentials()  # Remove authentication
        url = reverse('product-add-review', kwargs={'pk': self.product.pk})
        response = self.client.post(url, self.review_data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_get_product_reviews(self):
        Review.objects.create(
            product=self.product,
            user=self.user,
            rating=5,
            title='Great product',
            comment='Really enjoyed this product!'
        )
        url = reverse('product-reviews', kwargs={'pk': self.product.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)


class WishlistTests(APITestCase):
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
            price='699.99',
            category=self.category,
            sku='PHONE001',
            stock_quantity=50
        )
        self.token = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token.access_token}')

    def test_add_to_wishlist(self):
        url = reverse('product-add-to-wishlist', kwargs={'pk': self.product.pk})
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Wishlist.objects.count(), 1)

    def test_remove_from_wishlist(self):
        wishlist = Wishlist.objects.create(user=self.user, product=self.product)
        url = reverse('product-remove-from-wishlist', kwargs={'pk': self.product.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Wishlist.objects.count(), 0)

    def test_get_wishlist(self):
        Wishlist.objects.create(user=self.user, product=self.product)
        url = reverse('wishlist-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
