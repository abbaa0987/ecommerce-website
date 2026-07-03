from django.conf import settings
from django.db import models

from products.models import Product
from coupons.models import Coupon


class Order(models.Model):
    ORDER_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Packed'),
        ('shipped', 'Shipped'),
        ('completed', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]

    # User who placed the order.
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='orders'
    )
    # Customer contact details saved with the order.
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    address_line1 = models.CharField(max_length=255)
    address_line2 = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    country = models.CharField(max_length=100)
    # Optional coupon used for the order.
    coupon = models.ForeignKey(
        Coupon,
        on_delete=models.SET_NULL,
        blank=True,
        null=True
    )
    # Final discount amount applied.
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    # Total order amount after discounts.
    total = models.DecimalField(max_digits=10, decimal_places=2)
    # Current order status.
    status = models.CharField(
        max_length=20,
        choices=ORDER_STATUS_CHOICES,
        default='pending'
    )
    # Whether payment and order creation is complete.
    ordered = models.BooleanField(default=False)
    # Order creation timestamp.
    created_at = models.DateTimeField(auto_now_add=True)
    # Last status update timestamp.
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Order {self.id} by {self.user.username}"


class OrderItem(models.Model):
    # The order this item belongs to.
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items'
    )
    # Product that was ordered.
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE
    )
    # Quantity ordered.
    quantity = models.PositiveIntegerField(default=1)
    # Price recorded at the time of purchase.
    price = models.DecimalField(max_digits=10, decimal_places=2)
    # When the order item was created.
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"

    def get_total_price(self):
        return self.price * self.quantity


class PaymentTransaction(models.Model):
    PAYMENT_STATUS = [
        ('created', 'Created'),
        ('success', 'Success'),
        ('failed', 'Failed'),
    ]

    order = models.OneToOneField(
        'Order', on_delete=models.CASCADE, related_name='transaction'
    )
    provider = models.CharField(max_length=50, default='razorpay')
    provider_order_id = models.CharField(max_length=120, blank=True, null=True)
    provider_payment_id = models.CharField(max_length=120, blank=True, null=True)
    provider_signature = models.CharField(max_length=255, blank=True, null=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='created')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Transaction for Order {self.order.id} ({self.status})"
