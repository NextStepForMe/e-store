from django.contrib import admin
from .models import Order, OrderItem, ShippingAddress, Payment


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'quantity', 'price', 'discount_price')


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0
    readonly_fields = ('created_at', 'updated_at', 'transaction_id', 'gateway_response')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'user', 'status', 'payment_method', 'payment_status', 'total_amount', 'created_at')
    search_fields = ('order_number', 'user__username', 'user__email')
    list_filter = ('status', 'payment_method', 'payment_status', 'created_at')
    readonly_fields = ('created_at', 'updated_at', 'order_number')
    inlines = [OrderItemInline, PaymentInline]

    fieldsets = (
        ('Order Information', {
            'fields': ('user', 'order_number', 'status', 'payment_method', 'payment_status')
        }),
        ('Shipping Information', {
            'fields': ('shipping_address', 'shipping_city', 'shipping_state', 'shipping_postal_code', 'shipping_country', 'shipping_phone')
        }),
        ('Order Totals', {
            'fields': ('subtotal', 'tax_amount', 'shipping_cost', 'discount_amount', 'total_amount')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'shipped_date', 'delivered_date'),
            'classes': ('collapse',)
        })
    )

    def save_model(self, request, obj, form, change):
        if not change:  # creating a new order
            import uuid
            obj.order_number = f"ORD-{uuid.uuid4().hex[:8].upper()}"
        super().save_model(request, obj, form, change)


@admin.register(ShippingAddress)
class ShippingAddressAdmin(admin.ModelAdmin):
    list_display = ('user', 'address_type', 'is_default', 'city', 'state', 'country', 'created_at')
    search_fields = ('user__username', 'address', 'city', 'state', 'postal_code')
    list_filter = ('address_type', 'is_default', 'country', 'created_at')
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        ('Address Information', {
            'fields': ('user', 'address_type', 'is_default')
        }),
        ('Address Details', {
            'fields': ('address', 'city', 'state', 'postal_code', 'country', 'phone')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('order', 'payment_method', 'amount', 'status', 'transaction_id', 'created_at')
    search_fields = ('order__order_number', 'order__user__username', 'transaction_id')
    list_filter = ('payment_method', 'status', 'created_at')
    readonly_fields = ('created_at', 'updated_at', 'transaction_id', 'gateway_response')

    fieldsets = (
        ('Payment Information', {
            'fields': ('order', 'payment_method', 'amount', 'status')
        }),
        ('Transaction Details', {
            'fields': ('transaction_id', 'gateway_response'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

    def gateway_response(self, obj):
        import json
        if obj.gateway_response:
            return json.dumps(obj.gateway_response, indent=2)
        return "No response data"
    gateway_response.short_description = 'Gateway Response'