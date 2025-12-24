from django.shortcuts import render, redirect, get_object_or_404
from .models import MenuItem, Order, OrderItem


# ---------- MENU ----------
def menu(request):
    items = MenuItem.objects.all()
    return render(request, 'foodmenu/menu.html', {'items': items})


def item_detail(request, item_id):
    item = get_object_or_404(MenuItem, id=item_id)
    return render(request, 'foodmenu/item_detail.html', {'item': item})


# ---------- CART (SESSION BASED) ----------
def add_to_cart(request, item_id):
    cart = request.session.get('cart', {})
    cart[str(item_id)] = cart.get(str(item_id), 0) + 1
    request.session['cart'] = cart
    return redirect('cart_detail')


def cart_detail(request):
    cart = request.session.get('cart', {})
    items = []
    total = 0

    for item_id, qty in cart.items():
        item = get_object_or_404(MenuItem, id=item_id)
        subtotal = item.price * qty
        total += subtotal

        items.append({
            'item': item,
            'quantity': qty,
            'subtotal': subtotal
        })

    return render(request, 'cart/cart_detail.html', {
        'items': items,
        'total': total
    })


def remove_from_cart(request, item_id):
    cart = request.session.get('cart', {})
    cart.pop(str(item_id), None)
    request.session['cart'] = cart
    return redirect('cart_detail')


# ---------- CHECKOUT ----------
def checkout(request):
    cart = request.session.get('cart', {})

    if not cart:
        return redirect('menu')

    if request.method == 'POST':
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        payment_method = request.POST.get('payment')

        total = 0
        for item_id, qty in cart.items():
            item = MenuItem.objects.get(id=item_id)
            total += item.price * qty

        order = Order.objects.create(
            name=name,
            phone=phone,
            address=address,
            payment_method=payment_method,
            total_amount=total
        )

        for item_id, qty in cart.items():
            item = MenuItem.objects.get(id=item_id)
            OrderItem.objects.create(
                order=order,
                item=item,
                quantity=qty,
                price=item.price
            )

        request.session['cart'] = {}
        return render(request, 'cart/order_success.html', {'order': order})

    return render(request, 'cart/checkout.html')
