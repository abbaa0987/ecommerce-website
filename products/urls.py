from django.urls import path

from .views import category_detail, category_list, product_detail, product_search

urlpatterns = [
    path('', category_list, name='category_list'),
    path('search/', product_search, name='product_search'),
    path('product/<slug:slug>/', product_detail, name='product_detail'),
    path('<slug:slug>/', category_detail, name='category_detail'),
]
