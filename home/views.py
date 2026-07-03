from django.shortcuts import render

from products.models import Category, Product


def index(request):
    """Render the homepage with featured and latest products."""
    categories = Category.objects.order_by('name')[:6]
    featured_products = Product.objects.filter(available=True).order_by('-created_at')[:4]
    latest_products = Product.objects.filter(available=True).order_by('-created_at')[:4]

    context = {
        'categories': categories,
        'featured_products': featured_products,
        'latest_products': latest_products,
    }
    return render(request, 'home/index.html', context)
