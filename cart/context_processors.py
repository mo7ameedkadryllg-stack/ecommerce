from decimal import Decimal
from django.db.models import Sum
from products.models import Product
from .models import Cart


def cart(request):
    data = {
        'cart_total_qty': 0,
        'cart_total_price': Decimal('0.00'),
    }
    cart = request.session.get('cart', {})
    total_qty = 0
    total_price = Decimal('0.00')
    for pid, item in cart.items():
        total_qty += int(item.get('quantity', 0))
        total_price += Decimal(str(item.get('price', '0'))) * int(item.get('quantity', 0))

    data['cart_total_qty'] = total_qty
    data['cart_total_price'] = total_price
    # expose a simple cart_count key to templates for legacy usage
    request.session['cart_count'] = total_qty
    return data


def cart_item_count(request):
    """Context processor that returns the total quantity of items in the cart.

    Handles both authenticated users (reads `Cart`/`CartItem` rows) and
    anonymous users (falls back to a Cart tied to the session_key, then to
    `request.session['cart']` which other code in the project may use).
    Returns: {'cart_item_count': <int>} for template usage.
    """
    total_qty = 0

    # Authenticated users: read the Cart for the user
    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).first()
        if cart:
            total_qty = cart.items.aggregate(total=Sum('quantity'))['total'] or 0
    else:
        # Anonymous: try session-backed Cart by session_key
        sk = request.session.session_key
        if sk:
            cart = Cart.objects.filter(session_key=sk).first()
            if cart:
                total_qty = cart.items.aggregate(total=Sum('quantity'))['total'] or 0

        # Fallback to legacy session dict structure if nothing in DB
        if not total_qty:
            sess_cart = request.session.get('cart', {})
            for _, item in sess_cart.items():
                try:
                    total_qty += int(item.get('quantity', 0))
                except Exception:
                    continue

    return {'cart_item_count': total_qty}
