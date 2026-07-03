from decimal import Decimal

from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone

from coupons.models import Coupon

PAYMENT_CHOICES = [
    ('cod', 'Cash on Delivery'),
    ('razorpay', 'Pay with Card / UPI (Razorpay)'),
]


class CheckoutForm(forms.Form):
    def __init__(self, *args, subtotal=None, **kwargs):
        self.subtotal = subtotal
        self.coupon = None
        super().__init__(*args, **kwargs)

    full_name = forms.CharField(
        max_length=100,
        label='Full Name',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full Name'})
    )
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'})
    )
    phone = forms.CharField(
        max_length=20,
        label='Phone',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone'})
    )
    address = forms.CharField(
        label='Address',
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Street address, building, apartment, etc.'})
    )
    city = forms.CharField(
        max_length=100,
        label='City',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'City'})
    )
    state = forms.CharField(
        max_length=100,
        label='State',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'State'})
    )
    pincode = forms.CharField(
        max_length=20,
        label='Pincode',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Pincode'})
    )
    coupon_code = forms.CharField(
        max_length=50,
        label='Coupon code',
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter coupon code (optional)'}),
    )
    payment_method = forms.ChoiceField(
        choices=PAYMENT_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        initial='cod',
        label='Payment Method',
    )

    def clean_coupon_code(self):
        coupon_code = self.cleaned_data.get('coupon_code', '').strip()
        if not coupon_code:
            return coupon_code

        try:
            coupon = Coupon.objects.get(
                code__iexact=coupon_code,
                active=True,
                valid_from__lte=timezone.now(),
                valid_to__gte=timezone.now(),
            )
        except Coupon.DoesNotExist:
            raise ValidationError('Coupon code is not valid or expired.')

        if self.subtotal is not None and self.subtotal < coupon.minimum_amount:
            raise ValidationError(f'Coupon requires minimum order amount of ${coupon.minimum_amount}.')

        self.coupon = coupon
        return coupon_code
