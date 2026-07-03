from django.contrib import admin

from .models import Coupon


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = (
        'code',
        'discount_type',
        'discount_value',
        'minimum_amount',
        'active',
        'valid_from',
        'valid_to',
    )
    search_fields = ('code',)
    list_filter = ('discount_type', 'active', 'valid_from', 'valid_to')
    ordering = ('code',)
    list_per_page = 25
