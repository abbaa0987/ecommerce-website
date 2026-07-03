from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver

from .utils import get_or_create_cart, merge_guest_cart_with_user_cart


@receiver(user_logged_in)
def merge_cart_on_login(sender, user, request, **kwargs):
    """Merge the anonymous session cart into the user's cart after login."""
    guest_cart_id = request.session.get('cart_id')
    if not guest_cart_id:
        return

    from .models import Cart

    guest_cart = Cart.objects.filter(pk=guest_cart_id, user__isnull=True).first()
    if not guest_cart:
        return

    user_cart, _ = Cart.objects.get_or_create(user=user)
    if guest_cart.pk != user_cart.pk:
        merge_guest_cart_with_user_cart(guest_cart, user_cart)
    request.session['cart_id'] = user_cart.id
