from django.conf import settings
from django.db import models


class CustomerProfile(models.Model):
    # One-to-one link to Django's built-in user model.
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile'
    )
    # Optional phone number for the customer.
    phone_number = models.CharField(max_length=20, blank=True)
    # Shipping address fields for the customer.
    address_line1 = models.CharField(max_length=255, blank=True)
    address_line2 = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    country = models.CharField(max_length=100, blank=True)
    # When the profile was created.
    created_at = models.DateTimeField(auto_now_add=True)
    # When the profile was last updated.
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Profile for {self.user.username}"
