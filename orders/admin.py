from django.contrib import admin

from .models import Order, OrderItem
from .models import PaymentTransaction


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'quantity', 'price')
    fields = ('product', 'quantity', 'price', 'created_at')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'status', 'ordered', 'total', 'created_at')
    search_fields = (
        'user__username',
        'user__email',
        'id',
        'coupon__code',
    )
    list_filter = ('status', 'ordered', 'created_at')
    date_hierarchy = 'created_at'
    inlines = (OrderItemInline,)
    ordering = ('-created_at',)
    list_per_page = 25
    fieldsets = (
        ('Customer information', {
            'fields': (
                'user',
                'first_name',
                'last_name',
                'email',
                'phone',
            ),
        }),
        ('Shipping address', {
            'fields': (
                'address_line1',
                'address_line2',
                'city',
                'state',
                'postal_code',
                'country',
            ),
        }),
        ('Order details', {
            'fields': (
                'coupon',
                'discount',
                'total',
                'status',
                'ordered',
            ),
        }),
    )


@admin.register(PaymentTransaction)
class PaymentTransactionAdmin(admin.ModelAdmin):
    list_display = ('order', 'provider', 'provider_order_id', 'provider_payment_id', 'status', 'amount', 'created_at')
    search_fields = ('order__id', 'provider_order_id', 'provider_payment_id')
    list_filter = ('status', 'provider', 'created_at')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'product', 'quantity', 'price', 'created_at')
    search_fields = ('order__id', 'product__name')
    list_filter = ('created_at',)
    ordering = ('-created_at',)
    list_per_page = 25
