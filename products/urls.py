from django.urls import path
from .views import product_list, product_detail, admin_products, add_product, delete_product, edit_product

urlpatterns = [
    path('', product_list, name='product_list'),
    path('product/<int:pk>/', product_detail, name='product_detail'),
    path('admin-panel/products/', admin_products, name='admin_products'),
    path('admin-panel/products/add/', add_product, name='add_product'),
    path('admin-panel/products/delete/<int:pk>/', delete_product, name='delete_product'),
    path('admin-panel/products/edit/<int:pk>/', edit_product, name='edit_product'),
]