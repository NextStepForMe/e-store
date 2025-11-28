from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import UserProfile, UserAddress, UserPaymentMethod, UserActivity


class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'


class UserAddressInline(admin.TabularInline):
    model = UserAddress
    extra = 1


class UserPaymentMethodInline(admin.TabularInline):
    model = UserPaymentMethod
    extra = 1


class UserActivityInline(admin.TabularInline):
    model = UserActivity
    extra = 0
    readonly_fields = ('created_at', 'activity_type', 'description', 'ip_address', 'user_agent')
    can_delete = False


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'email_verified', 'phone_verified', 'is_seller', 'created_at')
    search_fields = ('user__username', 'user__email', 'phone')
    list_filter = ('gender', 'email_verified', 'phone_verified', 'is_seller', 'created_at')
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        ('Basic Information', {
            'fields': ('user', 'phone', 'date_of_birth', 'gender')
        }),
        ('Profile Details', {
            'fields': ('bio', 'avatar')
        }),
        ('Verification', {
            'fields': ('email_verified', 'phone_verified', 'is_seller')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


@admin.register(UserAddress)
class UserAddressAdmin(admin.ModelAdmin):
    list_display = ('user', 'address_type', 'is_default', 'city', 'state', 'country', 'created_at')
    search_fields = ('user__username', 'address_line_1', 'city', 'state', 'postal_code')
    list_filter = ('address_type', 'is_default', 'country', 'created_at')
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        ('Address Information', {
            'fields': ('user', 'address_type', 'is_default')
        }),
        ('Address Details', {
            'fields': ('address_line_1', 'address_line_2', 'city', 'state', 'postal_code', 'country')
        }),
        ('Additional Information', {
            'fields': ('landmark', 'notes')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


@admin.register(UserPaymentMethod)
class UserPaymentMethodAdmin(admin.ModelAdmin):
    list_display = ('user', 'payment_type', 'card_brand', 'card_number_last4', 'is_default', 'is_active', 'created_at')
    search_fields = ('user__username', 'card_brand', 'bank_name', 'card_number_last4')
    list_filter = ('payment_type', 'card_brand', 'is_default', 'is_active', 'created_at')
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        ('Payment Information', {
            'fields': ('user', 'payment_type', 'is_default', 'is_active')
        }),
        ('Card Details', {
            'fields': ('card_number_last4', 'card_brand', 'expiry_month', 'expiry_year'),
            'classes': ('collapse',),
            'description': 'Only store last 4 digits for security'
        }),
        ('Bank Details', {
            'fields': ('bank_name', 'account_number_last4'),
            'classes': ('collapse',)
        }),
        ('Gateway Information', {
            'fields': ('gateway_token', 'gateway_customer_id'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    list_display = ('user', 'activity_type', 'description', 'ip_address', 'created_at')
    search_fields = ('user__username', 'description', 'ip_address')
    list_filter = ('activity_type', 'created_at')
    readonly_fields = ('user', 'activity_type', 'description', 'ip_address', 'user_agent', 'created_at')

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


# Extend the default User admin
class UserAdmin(BaseUserAdmin):
    inlines = (UserProfileInline, UserAddressInline, UserPaymentMethodInline, UserActivityInline)
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'is_active', 'date_joined')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'groups', 'date_joined')


# Re-register UserAdmin
admin.site.unregister(User)
admin.site.register(User, UserAdmin)
