from django.contrib import admin
from .models import Cart, CartItem, Coupon, AppliedCoupon


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    readonly_fields = ('created_at', 'updated_at')


class AppliedCouponInline(admin.TabularInline):
    model = AppliedCoupon
    extra = 0
    readonly_fields = ('created_at',)


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('user', 'total_items', 'total_price', 'tax_amount', 'total_with_tax', 'created_at', 'updated_at')
    search_fields = ('user__username', 'user__email')
    list_filter = ('created_at', 'updated_at')
    readonly_fields = ('created_at', 'updated_at')
    inlines = [CartItemInline, AppliedCouponInline]

    def total_items(self, obj):
        return obj.total_items
    total_items.short_description = 'Total Items'

    def total_price(self, obj):
        return f"${obj.total_price:.2f}"
    total_price.short_description = 'Total Price'

    def tax_amount(self, obj):
        return f"${obj.tax_amount:.2f}"
    tax_amount.short_description = 'Tax Amount'

    def total_with_tax(self, obj):
        return f"${obj.total_with_tax:.2f}"
    total_with_tax.short_description = 'Total with Tax'


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('cart', 'product', 'quantity', 'effective_price', 'total_price', 'savings', 'created_at')
    search_fields = ('cart__user__username', 'product__name')
    list_filter = ('created_at', 'updated_at')
    readonly_fields = ('created_at', 'updated_at')

    def effective_price(self, obj):
        return f"${obj.effective_price:.2f}"
    effective_price.short_description = 'Effective Price'

    def total_price(self, obj):
        return f"${obj.total_price:.2f}"
    total_price.short_description = 'Total Price'

    def savings(self, obj):
        return f"${obj.savings:.2f}"
    savings.short_description = 'Savings'


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ('code', 'discount_type', 'discount_value', 'minimum_amount', 'usage_limit', 'usage_count', 'is_active', 'valid_from', 'valid_until')
    search_fields = ('code', 'description')
    list_filter = ('discount_type', 'is_active', 'valid_from', 'valid_until')
    readonly_fields = ('created_at', 'updated_at', 'usage_count')

    fieldsets = (
        ('Basic Information', {
            'fields': ('code', 'description', 'is_active')
        }),
        ('Discount Details', {
            'fields': ('discount_type', 'discount_value', 'minimum_amount')
        }),
        ('Usage Limits', {
            'fields': ('usage_limit', 'usage_count')
        }),
        ('Validity Period', {
            'fields': ('valid_from', 'valid_until')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

    def get_readonly_fields(self, request, obj=None):
        if obj:  # editing an existing object
            return ('created_at', 'updated_at', 'usage_count')
        return ('created_at', 'updated_at', 'usage_count')


@admin.register(AppliedCoupon)
class AppliedCouponAdmin(admin.ModelAdmin):
    list_display = ('cart', 'coupon', 'discount_amount', 'created_at')
    search_fields = ('cart__user__username', 'coupon__code')
    list_filter = ('created_at',)
    readonly_fields = ('created_at',)

    def discount_amount(self, obj):
        return f"${obj.discount_amount:.2f}"
    discount_amount.short_description = 'Discount Amount'
