from decimal import Decimal

from django.conf import settings
from django.db import models

from products.models import Product


class Cart(models.Model):
    # If the user is logged in, link the cart to their account.
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='carts',
        blank=True,
        null=True
    )
    # Track when the cart was created.
    created_at = models.DateTimeField(auto_now_add=True)
    # Track when the cart was last updated.
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Cart {self.id}"

    def get_total(self):
        # Sum of all cart item amounts.
        return sum(item.get_total_price() for item in self.items.all())


class CartItem(models.Model):
    # The cart that contains this item.
    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,
        related_name='items'
    )
    # Product added to the cart.
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE
    )
    # Number of units the customer wants to purchase.
    quantity = models.PositiveIntegerField(default=1)
    # When the item was added to the cart.
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('cart', 'product')

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"

    def get_total_price(self):
        # Use discounted price when available, otherwise use regular price.
        unit_price = self.product.discount_price if self.product.discount_price else self.product.price
        return unit_price * self.quantity
