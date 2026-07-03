from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from products.models import Product
from .models import Wishlist


@login_required
def wishlist_detail(request):
    items = Wishlist.objects.filter(user=request.user).select_related('product')
    return render(request, 'wishlist/wishlist_detail.html', {'items': items})


@login_required
def wishlist_add(request, slug):
    product = get_object_or_404(Product, slug=slug, available=True)
    if request.method != 'POST':
        return redirect('product_detail', slug=product.slug)

    wishlist_item, created = Wishlist.objects.get_or_create(user=request.user, product=product)
    if created:
        messages.success(request, f'Added {product.name} to your wishlist.')
    else:
        messages.info(request, f'{product.name} is already in your wishlist.')
    return redirect('wishlist_detail')


@login_required
def wishlist_remove(request, item_id):
    item = get_object_or_404(Wishlist, id=item_id, user=request.user)
    item.delete()
    messages.success(request, f'Removed {item.product.name} from your wishlist.')
    return redirect('wishlist_detail')
