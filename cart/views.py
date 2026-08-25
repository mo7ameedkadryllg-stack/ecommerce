from decimal import Decimal
from django.shortcuts import redirect, render, get_object_or_404
from django.urls import reverse
from django.http import JsonResponse
from django.contrib import messages
from django.db.models import Sum

from .models import Cart, CartItem
from products.models import Product


def _ensure_session(request):
    # ensure session_key exists for anonymous users
    if not request.session.session_key:
        request.session.save()
    return request.session.session_key


def _get_or_create_cart(request):
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
    else:
        sk = _ensure_session(request)
        cart, _ = Cart.objects.get_or_create(session_key=sk)
    return cart


def add_to_cart(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    quantity = int(request.POST.get('quantity', 1)) if request.method == 'POST' else int(request.GET.get('quantity', 1))
    if quantity < 1:
        messages.error(request, 'Quantity must be at least 1.')
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'error': 'Quantity must be at least 1.'}, status=400)
        return redirect(request.META.get('HTTP_REFERER', reverse('products:product_list')))

    if quantity > product.stock:
        messages.error(request, 'Not enough stock available.')
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'error': 'Not enough stock available.'}, status=400)
        return redirect(request.META.get('HTTP_REFERER', reverse('products:product_list')))

    cart = _get_or_create_cart(request)
    item, created = CartItem.objects.get_or_create(cart=cart, product=product, defaults={'quantity': quantity})
    if not created:
        new_qty = item.quantity + quantity
        if new_qty > product.stock:
            messages.error(request, 'Adding that many exceeds available stock.')
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'error': 'Adding that many exceeds available stock.'}, status=400)
            return redirect(request.META.get('HTTP_REFERER', reverse('cart:detail')))
        item.quantity = new_qty
        item.save()

    # compute total quantity in cart
    total_qty = cart.items.aggregate(total=Sum('quantity'))['total'] or 0

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'message': f'Added {product.name} to cart.', 'cart_total_qty': total_qty})

    messages.success(request, f'Added {product.name} to cart.')
    return redirect(request.META.get('HTTP_REFERER', reverse('products:product_list')))


def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, pk=item_id)
    # allow removal by owner only
    if item.cart.user and request.user.is_authenticated and item.cart.user != request.user:
        messages.error(request, 'Not allowed.')
        return redirect('cart:detail')
    item.delete()
    messages.success(request, 'Item removed from cart.')
    return redirect('cart:detail')


def update_cart_quantity(request, item_id):
    item = get_object_or_404(CartItem, pk=item_id)
    action = request.POST.get('action')
    if action == 'increase':
        if item.quantity + 1 > item.product.stock:
            messages.error(request, 'Cannot increase beyond available stock.')
        else:
            item.quantity += 1
            item.save()
            messages.success(request, 'Quantity updated.')
    elif action == 'decrease':
        if item.quantity - 1 < 1:
            messages.error(request, 'Quantity cannot be less than 1.')
        else:
            item.quantity -= 1
            item.save()
            messages.success(request, 'Quantity updated.')
    else:
        # set absolute value
        try:
            q = int(request.POST.get('quantity', item.quantity))
            if q < 1:
                messages.error(request, 'Quantity must be at least 1.')
            elif q > item.product.stock:
                messages.error(request, 'Quantity exceeds available stock.')
            else:
                item.quantity = q
                item.save()
                messages.success(request, 'Quantity updated.')
        except Exception:
            messages.error(request, 'Invalid quantity value.')

    return redirect('cart:detail')


def cart_detail(request):
    cart = None
    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).first()
    else:
        sk = request.session.session_key
        if sk:
            cart = Cart.objects.filter(session_key=sk).first()

    # Handle clear=1 parameter
    if request.GET.get('clear') == '1' and cart:
        cart.items.all().delete()
        messages.success(request, 'Cart cleared.')
        return redirect('cart:detail')

    items = []
    total = Decimal('0.00')
    if cart:
        for it in cart.items.select_related('product').all():
            subtotal = it.product.price * it.quantity
            total += subtotal
            items.append({'item': it, 'product': it.product, 'quantity': it.quantity, 'subtotal': subtotal})

    return render(request, 'cart/cart.html', {'items': items, 'total': total})
