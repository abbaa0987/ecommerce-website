from decimal import Decimal

from django.conf import settings
from django.shortcuts import get_object_or_404

from .models import Cart, CartItem
from products.models import Product

SESSION_CART_ID = 'cart_id'


def get_or_create_cart(request):
    """Return the active cart for this request, using session or user cart."""
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
        request.session[SESSION_CART_ID] = cart.id
        return cart

    cart_id = request.session.get(SESSION_CART_ID)
    if cart_id:
        cart = Cart.objects.filter(pk=cart_id, user__isnull=True).first()
        if cart:
            return cart

    cart = Cart.objects.create()
    request.session[SESSION_CART_ID] = cart.id
    return cart


def add_product_to_cart(cart, product_slug, quantity=1):
    """Add a product to the cart or increase quantity if it already exists."""
    product = get_object_or_404(Product, slug=product_slug, available=True)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        cart_item.quantity += quantity
    else:
        cart_item.quantity = quantity
    cart_item.save()
    return cart_item


def merge_guest_cart_with_user_cart(guest_cart, user_cart):
    """Move items from an anonymous cart into the user's cart."""
    for item in guest_cart.items.all():
        existing_item = CartItem.objects.filter(cart=user_cart, product=item.product).first()
        if existing_item:
            existing_item.quantity += item.quantity
            existing_item.save()
        else:
            item.cart = user_cart
            item.save()
    guest_cart.delete()


def calculate_cart_totals(cart):
    subtotal = sum(item.get_total_price() for item in cart.items.all())
    tax = subtotal * Decimal(getattr(settings, 'CART_TAX_RATE', 0.1))
    shipping = Decimal(getattr(settings, 'CART_SHIPPING_COST', 10.00)) if subtotal > 0 else Decimal('0.00')
    total = subtotal + tax + shipping
    return {
        'subtotal': subtotal,
        'tax': tax,
        'shipping': shipping,
        'total': total,
    }
