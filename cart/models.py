from django.db import models
from django.contrib.auth.models import User
from products.models import Product
from django.core.validators import MinValueValidator


class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='cart')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Cart"
        verbose_name_plural = "Carts"

    def __str__(self):
        return f"Cart for {self.user.username}"

    @property
    def total_items(self):
        return sum(item.quantity for item in self.items.all())

    @property
    def total_price(self):
        total = 0
        for item in self.items.all():
            total += item.effective_price * item.quantity
        return total

    @property
    def subtotal(self):
        return self.total_price

    @property
    def tax_amount(self):
        from decimal import Decimal
        return self.total_price * Decimal('0.1')  # 10% tax

    @property
    def total_with_tax(self):
        return self.total_price + self.tax_amount


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['cart', 'product']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.cart.user.username} - {self.product.name} ({self.quantity})"

    @property
    def effective_price(self):
        return self.product.effective_price

    @property
    def total_price(self):
        return self.effective_price * self.quantity

    @property
    def savings(self):
        if self.product.discount_price:
            return (self.product.price - self.product.discount_price) * self.quantity
        return 0


class Coupon(models.Model):
    code = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    discount_type = models.CharField(max_length=20, choices=[
        ('percentage', 'Percentage'),
        ('fixed', 'Fixed Amount'),
    ])
    discount_value = models.DecimalField(max_digits=10, decimal_places=2)
    minimum_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    usage_limit = models.PositiveIntegerField(null=True, blank=True)
    usage_count = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    valid_from = models.DateTimeField()
    valid_until = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.code

    @property
    def is_valid(self):
        from django.utils import timezone
        now = timezone.now()
        return (
            self.is_active and
            self.valid_from <= now <= self.valid_until and
            (self.usage_limit is None or self.usage_count < self.usage_limit)
        )

    def calculate_discount(self, cart_total):
        if not self.is_valid or cart_total < self.minimum_amount:
            return 0

        if self.discount_type == 'percentage':
            return min(cart_total * (self.discount_value / 100), cart_total)
        else:  # fixed
            return min(self.discount_value, cart_total)

    def use_coupon(self):
        if self.usage_limit:
            self.usage_count += 1
            self.save()


class AppliedCoupon(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='applied_coupons')
    coupon = models.ForeignKey(Coupon, on_delete=models.CASCADE)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['cart', 'coupon']

    def __str__(self):
        return f"{self.cart.user.username} - {self.coupon.code} - ${self.discount_amount}"
