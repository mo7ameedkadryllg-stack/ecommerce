from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib import messages
from django.db import transaction

from cart.models import Cart, CartItem
from orders.forms import OrderForm
from orders.models import Order, OrderItem
from products.models import Product


def checkout(request):
    # find cart for user or session
    cart = None
    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).first()
    else:
        sk = request.session.session_key
        if sk:
            cart = Cart.objects.filter(session_key=sk).first()

    if not cart or not cart.items.exists():
        messages.info(request, 'Your cart is empty.')
        return redirect('cart:detail')

    items = []
    total = Decimal('0.00')
    for it in cart.items.select_related('product').all():
        subtotal = it.product.price * it.quantity
        total += subtotal
        items.append({'product': it.product, 'quantity': it.quantity, 'subtotal': subtotal})

    guest_checkout = request.session.get('guest_checkout', False)

    if not request.user.is_authenticated and not guest_checkout:
        if request.method == 'POST' and 'continue_guest' in request.POST:
            request.session['guest_checkout'] = True
            return redirect('checkout')

        return render(
            request,
            'checkout.html',
            {
                'form': None,
                'items': items,
                'total': total,
                'guest_checkout': False,
                'require_login': True,
            },
        )

    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                total = Decimal('0.00')
                for it in cart.items.select_related('product').all():
                    if it.quantity > it.product.stock:
                        messages.error(request, f'Not enough stock for {it.product.name}.')
                        return redirect('cart:detail')
                    total += it.product.price * it.quantity

                order = Order.objects.create(
                    user=request.user if request.user.is_authenticated else None,
                    full_name=form.cleaned_data['full_name'],
                    email=form.cleaned_data['email'],
                    address=form.cleaned_data['address'],
                    phone=form.cleaned_data['phone'],
                    total_price=total,
                )

                for it in cart.items.select_related('product').all():
                    OrderItem.objects.create(
                        order=order,
                        product=it.product,
                        price_at_purchase=it.product.price,
                        quantity=it.quantity,
                    )
                    p = it.product
                    p.stock = max(0, p.stock - it.quantity)
                    p.save()

                cart.items.all().delete()
                cart.delete()

                if not request.user.is_authenticated:
                    request.session.pop('guest_checkout', None)

                messages.success(request, 'Order created successfully.')
                return redirect(reverse('order_success', args=[order.pk]))
    else:
        initial = {}
        if request.user.is_authenticated:
            try:
                initial['full_name'] = f"{request.user.first_name} {request.user.last_name}".strip()
                initial['email'] = request.user.email
            except Exception:
                pass
        form = OrderForm(initial=initial)

    return render(
        request,
        'checkout.html',
        {
            'form': form,
            'items': items,
            'total': total,
            'guest_checkout': request.session.get('guest_checkout', False),
            'require_login': False,
        },
    )


def order_success(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    return render(request, 'order_success.html', {'order': order})

from django.contrib.auth.decorators import login_required

@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'orders/order_history.html', {'orders': orders})
