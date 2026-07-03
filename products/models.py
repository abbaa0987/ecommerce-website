from django.conf import settings
from django.db import models
from django.db.models import Avg


class Category(models.Model):
    # User-friendly name for the category.
    name = models.CharField(max_length=200)
    # URL slug used to build clean category URLs.
    slug = models.SlugField(max_length=200, unique=True)
    # Optional long description that appears on category pages.
    description = models.TextField(blank=True)
    # Automatically set when the category is first created.
    created_at = models.DateTimeField(auto_now_add=True)
    # Automatically updated each time the category is changed.
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'Categories'

    def __str__(self):
        return self.name


class Product(models.Model):
    # Link each product to a single category.
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='products'
    )
    # Product title shown on the product page.
    name = models.CharField(max_length=250)
    # Unique URL slug for the product.
    slug = models.SlugField(max_length=250, unique=True)
    # Product brand name.
    brand = models.CharField(max_length=120, blank=True)
    # Unique stock keeping unit identifier.
    sku = models.CharField(max_length=100, unique=True)
    # Short or long description of the product.
    description = models.TextField()
    # Main product image stored in the media folder.
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    # Product price using DecimalField for money values.
    price = models.DecimalField(max_digits=10, decimal_places=2)
    # Optional discounted price displayed alongside the original price.
    discount_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        help_text='Enter a discounted price if this item is on sale.',
    )
    # Number of items currently in stock.
    stock = models.PositiveIntegerField(default=0)
    # Whether the product is available for purchase.
    available = models.BooleanField(default=True)
    # When the product was first added.
    created_at = models.DateTimeField(auto_now_add=True)
    # Last time the product was updated.
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def average_rating(self):
        reviews = self.reviews.filter(is_approved=True)
        if not reviews.exists():
            return 0
        return reviews.aggregate(Avg('rating'))['rating__avg']

    def approved_reviews(self):
        return self.reviews.filter(is_approved=True).order_by('-created_at')
    def average_rating(self):
        reviews = self.reviews.filter(is_approved=True)
        if not reviews.exists():
            return 0
        return reviews.aggregate(models.Avg('rating'))['rating__avg']

    def approved_reviews(self):
        return self.reviews.filter(is_approved=True).order_by('-created_at')


class ProductReview(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='reviews'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='product_reviews'
    )
    rating = models.PositiveSmallIntegerField()
    comment = models.TextField()
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ('product', 'user')

    def __str__(self):
        return f"Review for {self.product.name} by {self.user.username}"

    def rating_stars(self):
        return range(self.rating)


class ProductImage(models.Model):
    # Link back to the product for this image.
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='images'
    )
    # Actual image file for the product.
    image = models.ImageField(upload_to='products/images/')
    # Optional alt text for accessibility and SEO.
    alt_text = models.CharField(max_length=255, blank=True)
    # The time this image was added.
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for {self.product.name}"
