from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.shortcuts import get_object_or_404, redirect, render

from orders.models import OrderItem
from .forms import ProductReviewForm
from .models import Category, Product, ProductReview


def category_list(request):
    """Display a list of all product categories."""
    categories = Category.objects.order_by('name')
    return render(request, 'products/category_list.html', {'categories': categories})


def category_detail(request, slug):
    """Display products for a single category with sorting and pagination."""
    category = get_object_or_404(Category, slug=slug)
    sort = request.GET.get('sort', 'name')
    page = request.GET.get('page', 1)

    sort_options = {
        'name': 'name',
        'price_asc': 'price',
        'price_desc': '-price',
        'newest': '-created_at',
        'oldest': 'created_at',
    }
    order_by = sort_options.get(sort, 'name')

    products = category.products.filter(available=True).order_by(order_by)
    paginator = Paginator(products, 8)

    try:
        products_page = paginator.page(page)
    except PageNotAnInteger:
        products_page = paginator.page(1)
    except EmptyPage:
        products_page = paginator.page(paginator.num_pages)

    context = {
        'category': category,
        'products': products_page,
        'sort': sort,
        'sort_options': [
            ('name', 'Name (A-Z)'),
            ('price_asc', 'Price low to high'),
            ('price_desc', 'Price high to low'),
            ('newest', 'Newest first'),
            ('oldest', 'Oldest first'),
        ],
    }
    return render(request, 'products/category_detail.html', context)


def product_detail(request, slug):
    """Display a single product detail page."""
    product = get_object_or_404(Product, slug=slug, available=True)
    images = product.images.all()
    related_products = Product.objects.filter(
        available=True,
        category=product.category
    ).exclude(pk=product.pk).order_by('-created_at')[:4]

    approved_reviews = product.approved_reviews()
    average_rating = product.average_rating()
    review_count = approved_reviews.count()
    existing_review = None
    can_review = False
    has_purchased = False

    if request.user.is_authenticated:
        existing_review = ProductReview.objects.filter(product=product, user=request.user).first()
        has_purchased = OrderItem.objects.filter(
            order__user=request.user,
            order__ordered=True,
            order__status__in=['pending', 'processing', 'shipped', 'completed'],
            product=product,
        ).exists()
        can_review = has_purchased and existing_review is None

    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect('login')

        if not has_purchased:
            messages.error(request, 'You can only review products you have purchased.')
            return redirect(product.get_absolute_url())

        if existing_review:
            messages.error(request, 'You have already reviewed this product.')
            return redirect(product.get_absolute_url())

        review_form = ProductReviewForm(request.POST)
        if review_form.is_valid():
            review = review_form.save(commit=False)
            review.product = product
            review.user = request.user
            review.save()
            messages.success(request, 'Thank you! Your review is awaiting admin approval.')
            return redirect(product.get_absolute_url())
    else:
        review_form = ProductReviewForm()

    context = {
        'product': product,
        'images': images,
        'related_products': related_products,
        'approved_reviews': approved_reviews,
        'average_rating': average_rating,
        'review_count': review_count,
        'review_form': review_form,
        'can_review': can_review,
        'existing_review': existing_review,
    }
    return render(request, 'products/product_detail.html', context)


def product_search(request):
    """Handle search requests with filters and sorting using Django ORM only."""
    query = request.GET.get('q', '').strip()
    category_slug = request.GET.get('category', '')
    brand = request.GET.get('brand', '').strip()
    min_price = request.GET.get('min_price', '').strip()
    max_price = request.GET.get('max_price', '').strip()
    sort = request.GET.get('sort', 'name')
    page = request.GET.get('page', 1)

    products = Product.objects.filter(available=True)

    if query:
        products = products.filter(name__icontains=query)

    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)
    else:
        category = None

    if brand:
        products = products.filter(brand__iexact=brand)

    try:
        if min_price:
            products = products.filter(price__gte=Decimal(min_price))
        if max_price:
            products = products.filter(price__lte=Decimal(max_price))
    except InvalidOperation:
        pass

    sort_options = {
        'name': 'name',
        'price_asc': 'price',
        'price_desc': '-price',
        'newest': '-created_at',
        'oldest': 'created_at',
    }
    order_by = sort_options.get(sort, 'name')
    products = products.order_by(order_by)

    paginator = Paginator(products, 12)
    try:
        products_page = paginator.page(page)
    except PageNotAnInteger:
        products_page = paginator.page(1)
    except EmptyPage:
        products_page = paginator.page(paginator.num_pages)

    categories = Category.objects.order_by('name')
    brands = Product.objects.order_by('brand').values_list('brand', flat=True).distinct().exclude(brand='')

    context = {
        'products': products_page,
        'query': query,
        'category_slug': category_slug,
        'selected_brand': brand,
        'min_price': min_price,
        'max_price': max_price,
        'sort': sort,
        'sort_options': [
            ('name', 'Name (A-Z)'),
            ('price_asc', 'Price low to high'),
            ('price_desc', 'Price high to low'),
            ('newest', 'Newest first'),
            ('oldest', 'Oldest first'),
        ],
        'categories': categories,
        'brands': brands,
        'category': category,
    }
    return render(request, 'products/search_results.html', context)
