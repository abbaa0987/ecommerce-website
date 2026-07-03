from django.urls import path

from . import views

urlpatterns = [
    path('checkout/', views.checkout, name='checkout'),
    path('', views.order_list, name='order_list'),
    path('<int:order_id>/', views.order_detail, name='order_detail'),
    path('<int:order_id>/cancel/', views.cancel_order, name='cancel_order'),
    path('<int:order_id>/invoice/', views.order_invoice, name='order_invoice'),
    path('<int:order_id>/track/', views.order_track, name='order_track'),
    path('success/<int:order_id>/', views.order_success, name='order_success'),
    path('<int:order_id>/pay/', views.order_payment, name='order_payment'),
    path('<int:order_id>/create-payment-order/', views.create_payment_order, name='create_payment_order'),
    path('verify-payment/', views.verify_payment, name='verify_payment'),
    path('payment-failure/', views.payment_failure, name='payment_failure'),
]
