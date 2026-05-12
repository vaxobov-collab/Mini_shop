import requests
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required

# Modellarni import qilish
from products.models import Product
from .models import Cart, CartItem

# Telegram sozlamalari (Buni settings.py ga ko'chirish tavsiya etiladi)
BOT_TOKEN = "8279378873:AAHacFgl3Y7Ho2nqVAlAIYDBNNyeDJk5-Ps"
CHAT_ID = "-1003922459500"


@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    # Aktiv savatchani topamiz yoki yangi ochamiz
    cart, created = Cart.objects.get_or_create(user=request.user, is_active=True)

    # Savatchada bu mahsulot bormi yoki yo'qligini tekshiramiz
    cart_item, item_created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={'price': product.price}
    )

    if not item_created:
        cart_item.quantity += 1
        cart_item.save()

    return redirect('cart_detail')


@login_required
def cart_detail(request):
    cart, created = Cart.objects.get_or_create(user=request.user, is_active=True)
    return render(request, 'cart/detail.html', {'cart': cart})


@login_required
def update_cart_item(request, item_id, action):
    # Bu funksiya endi mustaqil, urls.py uni ko'ra oladi
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)

    if action == 'increment':
        item.quantity += 1
    elif action == 'decrement':
        if item.quantity > 1:
            item.quantity -= 1
        else:
            item.delete()  # Miqdor 0 bo'lib qolsa, o'chirib tashlaymiz
            return redirect('cart_detail')

    item.save()
    return redirect('cart_detail')


@login_required
def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    item.delete()
    return redirect('cart_detail')


@login_required
def checkout(request):
    cart = Cart.objects.filter(user=request.user, is_active=True).first()

    if not cart or not cart.items.exists():
        return redirect('product_list')

    # Xabar matnini tayyorlash
    message = f"📦 **Yangi buyurtma!**\n"
    message += f"👤 Foydalanuvchi: {request.user.username}\n"
    message += f"🛍 Mahsulotlar:\n"

    for i, item in enumerate(cart.items.all(), 1):
        message += f"{i}) {item.product.name} — {item.quantity} dona = {item.total} so'm\n"

    message += f"\n💳 **Umumiy summa: {cart.total_price} so'm**"

    # Telegramga yuborish
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": message,
        "parse_mode": "Markdown"
    }

    try:
        response = requests.post(url, data=payload)
        if response.status_code == 200:
            # Buyurtma muvaffaqiyatli ketgach, savatchani yopamiz
            cart.is_active = False
            cart.save()
            return render(request, 'cart/success.html')
        else:
            return render(request, 'cart/error.html', {"error": "Telegramga yuborishda xatolik."})
    except Exception as e:
        return render(request, 'cart/error.html', {"error": str(e)})