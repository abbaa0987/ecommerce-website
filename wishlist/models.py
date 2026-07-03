from django.conf import settings
from django.db import models

from products.models import Product


class Wishlist(models.Model):
    # Customer who owns the wishlist.
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='wishlist_items'
    )
    # Product the user wants to save for later.
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='wishlisted_in'
    )
    # When the product was added to the wishlist.
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'product')

    def __str__(self):
        return f"{self.user.username} wishes {self.product.name}"
