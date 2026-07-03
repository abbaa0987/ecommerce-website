from django.db import models
from django.utils import timezone


class Coupon(models.Model):
    DISCOUNT_TYPE_CHOICES = [
        ('fixed', 'Fixed amount'),
        ('percent', 'Percentage'),
    ]

    # Unique coupon code entered by the customer.
    code = models.CharField(max_length=50, unique=True)
    # Fixed or percentage discount type.
    discount_type = models.CharField(
        max_length=20,
        choices=DISCOUNT_TYPE_CHOICES,
        default='fixed'
    )
    # Discount amount or percentage value.
    discount_value = models.DecimalField(max_digits=10, decimal_places=2)
    # Minimum order amount required to use this coupon.
    minimum_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    # Coupon validity dates.
    valid_from = models.DateTimeField(default=timezone.now)
    valid_to = models.DateTimeField()
    # Whether the coupon can currently be used.
    active = models.BooleanField(default=True)
    # Track creation and updates.
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.code

    def is_valid(self):
        # Check if coupon is active and within its valid date range.
        now = timezone.now()
        return self.active and self.valid_from <= now <= self.valid_to
