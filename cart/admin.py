from django.contrib import admin

import cart.models as models
# Register your models here.

@admin.register(models.Cart)
class CartAdmin(admin.ModelAdmin):
    ...

@admin.register(models.CartItem)
class CartItemAdmin(admin.ModelAdmin):
    ...