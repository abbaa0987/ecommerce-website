from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import redirect, render

from orders.models import Order
from wishlist.models import Wishlist

from .forms import (
    AddressForm,
    CustomerProfileForm,
    UserRegistrationForm,
    UserUpdateForm,
)
from .models import CustomerProfile


def register(request):
    """Handle new account registration."""
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            CustomerProfile.objects.get_or_create(user=user)
            messages.success(request, 'Your account has been created. You can now log in.')
            return redirect('login')
        messages.error(request, 'Please fix the errors below.')
    else:
        form = UserRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


@login_required
def profile(request):
    """Allow users to update profile details."""
    profile, _ = CustomerProfile.objects.get_or_create(user=request.user)
    all_orders = Order.objects.filter(user=request.user).order_by('-created_at')
    wishlist_items = Wishlist.objects.filter(user=request.user).select_related('product')
    order_count = all_orders.count()
    wishlist_count = wishlist_items.count()
    recent_orders = all_orders[:5]
    recent_wishlist = wishlist_items[:5]

    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = CustomerProfileForm(request.POST, instance=profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile was updated successfully.')
            return redirect('profile')
        messages.error(request, 'Please correct the errors below.')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = CustomerProfileForm(instance=profile)

    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        'profile': profile,
        'order_count': order_count,
        'wishlist_count': wishlist_count,
        'recent_orders': recent_orders,
        'recent_wishlist': recent_wishlist,
    }
    return render(request, 'accounts/profile.html', context)


@login_required
def edit_address(request):
    """Allow users to update shipping address details only."""
    profile, _ = CustomerProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = AddressForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your address was updated successfully.')
            return redirect('profile')
        messages.error(request, 'Please correct the address information below.')
    else:
        form = AddressForm(instance=profile)

    return render(request, 'accounts/edit_address.html', {'form': form})
