from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from cart.utils import calculate_cart_totals, get_or_create_cart
from coupons.models import Coupon
from .forms import CheckoutForm
from .models import Order, OrderItem
from django.contrib.auth import get_user_model
from django.db.models import Sum
from django.contrib.admin.views.decorators import staff_member_required
import json
from decimal import Decimal
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
import razorpay
import hmac
import hashlib
from django.http import JsonResponse


@login_required
def checkout(request):
    cart = get_or_create_cart(request)
    if not cart.items.exists():
        messages.warning(request, 'Your cart is empty. Add items before checking out.')
        return redirect('cart_detail')

    totals = calculate_cart_totals(cart)
    coupon_discount = Decimal('0.00')
    coupon_code = ''
    effective_total = totals['total']

    if request.method == 'POST':
        form = CheckoutForm(request.POST, subtotal=totals['subtotal'])
        if form.is_valid():
            full_name = form.cleaned_data['full_name'].strip()
            names = full_name.split(None, 1)
            first_name = names[0]
            last_name = names[1] if len(names) > 1 else ''
            email = form.cleaned_data['email']
            phone = form.cleaned_data['phone']
            address = form.cleaned_data['address']
            city = form.cleaned_data['city']
            state = form.cleaned_data['state']
            pincode = form.cleaned_data['pincode']
            coupon_code = form.cleaned_data['coupon_code'].strip()
            coupon = form.coupon

            if coupon:
                if coupon.discount_type == 'fixed':
                    coupon_discount = coupon.discount_value
                else:
                    coupon_discount = (totals['subtotal'] * coupon.discount_value / Decimal('100.00')).quantize(Decimal('0.01'))
                effective_total = max(totals['total'] - coupon_discount, Decimal('0.00'))
            else:
                coupon_discount = Decimal('0.00')
                effective_total = totals['total']

            order = Order.objects.create(
                user=request.user,
                first_name=first_name,
                last_name=last_name,
                email=email,
                phone=phone,
                address_line1=address,
                address_line2='',
                city=city,
                state=state,
                postal_code=pincode,
                country='India',
                coupon=coupon,
                discount=coupon_discount,
                total=effective_total,
                status='pending',
                ordered=True,
            )

            for item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    quantity=item.quantity,
                    price=item.product.discount_price if item.product.discount_price else item.product.price,
                )

            cart.items.all().delete()
            messages.success(request, 'Your order has been placed successfully.')
            return redirect('order_success', order_id=order.id)
    else:
        form = CheckoutForm(
            initial={
                'email': request.user.email,
                'full_name': f"{request.user.first_name} {request.user.last_name}".strip(),
            },
            subtotal=totals['subtotal'],
        )

    return render(request, 'orders/checkout.html', {
        'form': form,
        'cart': cart,
        'totals': totals,
        'coupon_discount': coupon_discount,
        'coupon_code': coupon_code,
        'effective_total': effective_total,
    })


@login_required
def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'orders/order_success.html', {'order': order})


@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'orders/order_list.html', {'orders': orders})


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'orders/order_detail.html', {'order': order})


@login_required
def cancel_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if order.status in ['pending', 'processing']:
        order.status = 'cancelled'
        order.save()
        messages.success(request, 'Your order has been cancelled.')
    else:
        messages.error(request, 'This order cannot be cancelled at this stage.')
    return redirect('order_detail', order_id=order_id)


@login_required
def order_invoice(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'orders/order_invoice.html', {'order': order})


@login_required
def order_track(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'orders/order_track.html', {'order': order})


@staff_member_required
def admin_dashboard(request):
    """Custom admin dashboard with metrics and charts."""
    User = get_user_model()
    total_users = User.objects.count()
    total_orders = Order.objects.filter(ordered=True).count()
    revenue_agg = Order.objects.filter(ordered=True).exclude(status='cancelled').aggregate(total_revenue=Sum('total'))
    revenue = revenue_agg['total_revenue'] or Decimal('0.00')

    # Top selling products by quantity
    top_products_qs = OrderItem.objects.values('product__id', 'product__name').annotate(total_qty=Sum('quantity')).order_by('-total_qty')[:5]
    top_products = list(top_products_qs)

    # Recent orders and users
    recent_orders = Order.objects.order_by('-created_at')[:10]
    recent_users = User.objects.order_by('-date_joined')[:10]

    pending_orders = Order.objects.filter(status='pending').count()

    # Revenue by day for last 30 days
    from django.utils import timezone
    from datetime import timedelta

    today = timezone.now().date()
    labels = []
    data = []
    for i in range(29, -1, -1):
        day = today - timedelta(days=i)
        labels.append(day.strftime('%Y-%m-%d'))
        day_total = Order.objects.filter(
            ordered=True,
            created_at__date=day,
        ).exclude(status='cancelled').aggregate(sum=Sum('total'))['sum'] or 0
        data.append(float(day_total))

    context = {
        'total_users': total_users,
        'total_orders': total_orders,
        'revenue': revenue,
        'top_products': top_products,
        'recent_orders': recent_orders,
        'recent_users': recent_users,
        'pending_orders': pending_orders,
        'chart_labels': json.dumps(labels),
        'chart_data': json.dumps(data),
        'top_products_labels': json.dumps([p['product__name'] for p in top_products]),
        'top_products_values': json.dumps([int(p['total_qty']) for p in top_products]),
    }

    return render(request, 'admin/dashboard.html', context)


@login_required
def order_payment(request, order_id):
    """Render a small payment page that will call create_payment_order via JS."""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if order.ordered:
        messages.info(request, 'Order already completed.')
        return redirect('order_detail', order_id=order.id)
    amount = float(order.total)
    return render(request, 'orders/payment.html', {
        'order': order,
        'amount': amount,
        'razorpay_key': settings.RAZORPAY_KEY_ID,
    })


@login_required
def create_payment_order(request, order_id):
    """Create a Razorpay order and record a PaymentTransaction."""
    if request.method != 'POST':
        return JsonResponse({'error': 'Only POST allowed.'}, status=405)
    order = get_object_or_404(Order, id=order_id, user=request.user)
    # ensure we use paise
    amount_paise = int(order.total * Decimal('100'))

    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
    razorpay_order = client.order.create({'amount': amount_paise, 'currency': 'INR', 'receipt': f'order_{order.id}'})

    # save or update transaction
    tx, created = PaymentTransaction.objects.get_or_create(order=order, defaults={
        'provider_order_id': razorpay_order.get('id'),
        'amount': order.total,
        'status': 'created',
    })
    if not created:
        tx.provider_order_id = razorpay_order.get('id')
        tx.amount = order.total
        tx.status = 'created'
        tx.save()

    return JsonResponse({'razorpay_order_id': razorpay_order.get('id'), 'amount': amount_paise, 'key': settings.RAZORPAY_KEY_ID})


@csrf_exempt
@login_required
def verify_payment(request):
    """Verify Razorpay payment signature and finalize order."""
    if request.method != 'POST':
        return JsonResponse({'error': 'Only POST allowed.'}, status=405)

    payload = json.loads(request.body.decode('utf-8'))
    razorpay_order_id = payload.get('razorpay_order_id')
    razorpay_payment_id = payload.get('razorpay_payment_id')
    razorpay_signature = payload.get('razorpay_signature')
    order_id = payload.get('order_id')

    order = get_object_or_404(Order, id=order_id, user=request.user)

    # verify signature using HMAC SHA256
    msg = f"{razorpay_order_id}|{razorpay_payment_id}".encode()
    secret = settings.RAZORPAY_KEY_SECRET.encode()
    generated_sig = hmac.new(secret, msg, hashlib.sha256).hexdigest()

    tx, _ = PaymentTransaction.objects.get_or_create(order=order)
    tx.provider_payment_id = razorpay_payment_id
    tx.provider_signature = razorpay_signature

    if hmac.compare_digest(generated_sig, razorpay_signature):
        tx.status = 'success'
        tx.save()
        order.status = 'completed'
        order.ordered = True
        order.save()
        messages.success(request, 'Payment verified and order completed.')
        return JsonResponse({'success': True, 'redirect_url': reverse('order_success', args=[order.id])})
    else:
        tx.status = 'failed'
        tx.save()
        messages.error(request, 'Payment verification failed.')
        return JsonResponse({'success': False, 'redirect_url': reverse('payment_failure')})


def payment_failure(request):
    return render(request, 'orders/payment_failure.html')
