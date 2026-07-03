from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .models import CartItem
from .utils import (
    add_product_to_cart,
    calculate_cart_totals,
    get_or_create_cart,
)
from products.models import Product


def cart_detail(request):
    cart = get_or_create_cart(request)
    totals = calculate_cart_totals(cart)
    return render(request, 'cart/cart_detail.html', {'cart': cart, 'totals': totals})


def cart_add(request, slug):
    cart = get_or_create_cart(request)
    product = get_object_or_404(Product, slug=slug, available=True)
    try:
        quantity = int(request.POST.get('quantity', 1))
    except (TypeError, ValueError):
        quantity = 1

    quantity = max(quantity, 1)
    add_product_to_cart(cart, product.slug, quantity)
    messages.success(request, f'Added {product.name} to your cart.')
    return redirect('cart_detail')


def cart_update(request, item_id):
    cart = get_or_create_cart(request)
    cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)
    quantity = int(request.POST.get('quantity', cart_item.quantity))
    if quantity > 0:
        cart_item.quantity = quantity
        cart_item.save()
        messages.success(request, 'Cart updated successfully.')
    else:
        cart_item.delete()
        messages.success(request, 'Item removed from cart.')
    return redirect('cart_detail')


def cart_remove(request, item_id):
    cart = get_or_create_cart(request)
    cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)
    cart_item.delete()
    messages.success(request, 'Item removed from cart.')
    return redirect('cart_detail')
