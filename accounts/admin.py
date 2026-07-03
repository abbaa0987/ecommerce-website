from django.contrib import admin

from .models import CustomerProfile


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = (
        'user',
        'phone_number',
        'city',
        'state',
        'country',
        'created_at',
    )
    search_fields = (
        'user__username',
        'user__email',
        'phone_number',
        'city',
        'country',
    )
    list_filter = ('country', 'city', 'created_at')
    ordering = ('user__username',)
    list_per_page = 25
