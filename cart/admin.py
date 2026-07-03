from django.contrib import admin

from .models import Cart, CartItem


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    readonly_fields = ('get_product_price',)
    fields = ('product', 'quantity', 'get_product_price', 'added_at')
    autocomplete_fields = ('product',)

    def get_product_price(self, obj):
        return obj.product.price
    get_product_price.short_description = 'Unit price'


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'created_at', 'updated_at', 'item_count')
    search_fields = ('user__username', 'user__email', 'items__product__name')
    list_filter = ('created_at', 'updated_at')
    inlines = (CartItemInline,)
    ordering = ('-updated_at',)
    list_per_page = 25

    def item_count(self, obj):
        return obj.items.count()
    item_count.short_description = 'Total items'


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('cart', 'product', 'quantity', 'added_at')
    search_fields = ('product__name', 'cart__user__username', 'cart__id')
    list_filter = ('added_at',)
    ordering = ('-added_at',)
    list_per_page = 25
