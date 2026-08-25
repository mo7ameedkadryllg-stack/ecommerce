from decimal import Decimal, InvalidOperation

from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import HttpRequest

from .models import Product, Category


def product_list(request: HttpRequest):
    """Robust product listing with safe filtering and pagination.

    Behavior guarantees:
    - If request.GET contains no non-empty parameters: return all active products.
    - Filters applied only when parameters are non-empty and valid.
    - has_applied_filters is True when any known filter param is non-empty.
    - has_results reflects whether the queryset (before pagination) has any rows.
    """

    filter_errors = {}

    # Read raw parameters safely and strip whitespace
    q = (request.GET.get('q') or '').strip()
    price_min_raw = (request.GET.get('price_min') or '').strip()
    price_max_raw = (request.GET.get('price_max') or '').strip()
    category_raw = (request.GET.get('category') or '').strip()
    ordering = (request.GET.get('ordering') or '').strip()

    # Determine whether user provided any non-empty filtering parameter
    has_applied_filters = any(bool(x) for x in (q, price_min_raw, price_max_raw, category_raw, ordering))

    # Base queryset always shows active products
    qs = Product.objects.filter(is_active=True).select_related('category')

    # Only apply filters when user actually provided non-empty params
    if has_applied_filters:
        if q:
            qs = qs.filter(Q(name__icontains=q) | Q(description__icontains=q))

        # Parse price_min and price_max with validation
        price_min = None
        price_max = None
        if price_min_raw != '':
            try:
                price_min = Decimal(price_min_raw)
            except (InvalidOperation, ValueError):
                filter_errors['price_min'] = 'Minimum price must be a valid number.'
        if price_max_raw != '':
            try:
                price_max = Decimal(price_max_raw)
            except (InvalidOperation, ValueError):
                filter_errors['price_max'] = 'Maximum price must be a valid number.'

        # If both parsed, check logical consistency
        if (price_min is not None) and (price_max is not None):
            if price_min > price_max:
                filter_errors['price_range'] = 'Minimum price cannot be greater than maximum price.'

        # Apply price filters only when parsed and logically valid
        if price_min is not None and 'price_min' not in filter_errors:
            qs = qs.filter(price__gte=price_min)
        if price_max is not None and 'price_max' not in filter_errors:
            qs = qs.filter(price__lte=price_max)

        # category: allow numeric id or slug
        if category_raw != '':
            if category_raw.isdigit():
                qs = qs.filter(category__id=int(category_raw))
            else:
                qs = qs.filter(category__slug=category_raw)

        # safe ordering - whitelist allowed names
        allowed_ordering = {
            'price_asc': 'price',
            'price_desc': '-price',
            'name_asc': 'name',
            'name_desc': '-name',
            'created_at_desc': '-created_at',
            'created_at_asc': 'created_at',
        }
        if ordering in allowed_ordering:
            qs = qs.order_by(allowed_ordering[ordering])

    # Determine whether any results exist before pagination
    has_results = qs.exists()

    # Pagination
    page_size = 12
    paginator = Paginator(qs, page_size)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    # Build querystring for pagination links (preserve filters)
    base_q = request.GET.copy()
    if 'page' in base_q:
        del base_q['page']
    querystring = base_q.urlencode()

    context = {
        'products': page_obj,  # Page instance used by templates
        'categories': Category.objects.all(),
        'q': q,
        'price_min': price_min_raw,
        'price_max': price_max_raw,
        'selected_category': category_raw,
        'ordering': ordering,
        'has_applied_filters': has_applied_filters,
        'has_results': has_results,
        'querystring': querystring,
        'filter_errors': filter_errors,
    }
    return render(request, 'products/product_list.html', context)


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    return render(request, 'products/product_detail.html', {'product': product})

