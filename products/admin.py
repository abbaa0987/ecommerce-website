from django.contrib import admin
from django.utils.html import format_html

from .models import Category, Product, ProductImage, ProductReview


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    readonly_fields = ('image_preview',)
    fields = ('image', 'alt_text', 'image_preview')

    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" width="80" style="object-fit:contain; border:1px solid #ccc;" />',
                obj.image.url
            )
        return '-'
    image_preview.short_description = 'Preview'


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'created_at', 'updated_at')
    search_fields = ('name', 'slug', 'description')
    prepopulated_fields = {'slug': ('name',)}
    list_filter = ('created_at',)
    ordering = ('name',)
    list_per_page = 25
    date_hierarchy = 'created_at'


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'sku',
        'brand',
        'category',
        'price',
        'stock',
        'available',
        'created_at',
        'updated_at',
        'preview',
    )
    list_filter = ('available', 'category', 'brand', 'created_at')
    search_fields = ('name', 'sku', 'brand', 'description', 'category__name')
    prepopulated_fields = {'slug': ('name',)}
    inlines = (ProductImageInline,)
    ordering = ('name',)
    list_per_page = 25
    date_hierarchy = 'created_at'
    readonly_fields = ('preview',)
    fieldsets = (
        ('Basic information', {
            'fields': (
                'name',
                'slug',
                'category',
                'brand',
                'sku',
                'price',
                'stock',
                'available',
            ),
        }),
        ('Description and media', {
            'fields': ('description', 'image', 'preview'),
        }),
    )

    def preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" width="80" style="object-fit:contain; border:1px solid #ccc;" />',
                obj.image.url,
            )
        return '-'
    preview.short_description = 'Product Image'


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ('product', 'alt_text', 'created_at', 'image_preview')
    search_fields = ('product__name', 'alt_text')
    readonly_fields = ('image_preview',)
    ordering = ('-created_at',)
    list_per_page = 25

    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" width="80" style="object-fit:contain; border:1px solid #ccc;" />',
                obj.image.url
            )
        return '-'
    image_preview.short_description = 'Preview'


@admin.register(ProductReview)
class ProductReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'user', 'rating', 'is_approved', 'created_at')
    list_filter = ('is_approved', 'rating', 'created_at', 'product')
    search_fields = ('product__name', 'user__username', 'comment')
    actions = ['approve_reviews']
    ordering = ('-created_at',)
    list_per_page = 25

    def approve_reviews(self, request, queryset):
        queryset.update(is_approved=True)
    approve_reviews.short_description = 'Approve selected reviews'
