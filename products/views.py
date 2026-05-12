from django.shortcuts import render, get_object_or_404, redirect
from .models import Product, Category
from django.contrib.auth.decorators import user_passes_test
from .forms import ProductForm, CategoryForm # Buni hozir yaratamiz
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from .models import Product
from cart.models import CartItem, Cart

def product_list(request):
    categories = Category.objects.all()
    products = Product.objects.all()

    # Qidiruv logikasi
    search_query = request.GET.get('q')
    if search_query:
        products = products.filter(name__icontains=search_query)

    # Kategoriya bo'yicha filter
    category_id = request.GET.get('category')
    if category_id:
        products = products.filter(category_id=category_id)

    return render(request, 'products/index.html', {
        'products': products,
        'categories': categories
    })


def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.delete()
    return redirect('admin_products')


def edit_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    categories = Category.objects.all()
    
    if request.method == "POST":
        product.name = request.POST.get('name')
        product.price = request.POST.get('price')
        product.description = request.POST.get('description')
        product.category_id = request.POST.get('category')
        
        if request.FILES.get('image'):
            product.image = request.FILES.get('image')
            
        product.save()
        return redirect('admin_products')
    
    return render(request, 'products/edit_product.html', {
        'product': product,
        'categories': categories
    })




# @login_required(login_url="/accounts/login/") # Faqat ro'yxatdan o'tganlar savatga qo'sha oladi
# def add_to_cart(request, product_id):
#     user = request.user
#     cart, created = Cart.objects.get_or_create(user=request.user, is_active=True)
#     product = get_object_or_404(Product, id=product_id)
#
#     # Bazadan ushbu foydalanuvchi va mahsulotga tegishli qatorni qidiramiz
#     cart_item, created = CartItem.objects.get_or_create(
#         cart=cart,
#         product=product
#     )
#
#     if not created:
#         # Agar mahsulot allaqachon bazada bo'lsa, sonini oshiramiz
#         cart_item.quantity += 1
#         cart_item.save()
#
#     return redirect('product_list')

@login_required
def cart_detail(request):
    # Faqat joriy foydalanuvchiga tegishli mahsulotlarni olamiz
    cart_items = CartItem.objects.filter(user=request.user)
    
    total_price = sum(item.total_price for item in cart_items)
    
    return render(request, 'cart/detail.html', {
        'cart_items': cart_items,
        'total_price': total_price
    })

def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'products/detail.html', {'product': product})


# Admin ekanligini tekshirish uchun funksiya
def is_admin(user):
    return user.is_authenticated and user.role == 'admin'

@user_passes_test(is_admin)
def admin_products(request):
    products = Product.objects.all()
    categories = Category.objects.all()
    return render(request, 'products/admin_panel.html', {
        'products': products,
        'categories': categories
    })

@user_passes_test(is_admin)
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('admin_products')
    else:
        form = ProductForm()
    return render(request, 'products/product_form.html', {'form': form, 'title': "Mahsulot qo'shish"})