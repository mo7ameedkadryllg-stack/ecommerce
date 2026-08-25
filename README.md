# Ecommerce Prototype

This repository contains a Django 6.1 e-commerce prototype with `accounts`, `products`, and `cart` apps.

## Setup

1. Create and activate a Python 3.14+ virtual environment.

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Unix/macOS
source .venv/bin/activate
```

2. Install dependencies (Django):

```bash
pip install django==6.1
```

3. Apply migrations and create a superuser:

```bash
python manage.py migrate
python manage.py createsuperuser
```

4. (Optional) Seed sample data:

```bash
python manage.py seed_products
```

5. Run development server:

```bash
python manage.py runserver
```

Open http://127.0.0.1:8000/products/ to view the product listing.

## Notes
- After login or signup users are redirected to `/products/`.
- Cart is session-based and accessible only to authenticated users.
- Admin can manage categories and products via Django admin.

## Test Plan (quick verification)

1. Login/Signup:
   - Visit `/accounts/signup/`, create an account, ensure you're redirected to the product list.
   - Visit `/accounts/login/`, log in and verify redirection to `/products/`.

2. Product browsing:
   - Browse `/products/`, try search, category filter, price range, and ordering.
   - Confirm pagination preserves filters and search.

3. Product detail:
   - Open a product detail page, change quantity, click "Add to Cart".

4. Cart behavior (authenticated):
   - Add items, increase/decrease quantity, remove items, clear cart.
   - Confirm total price and qty update accordingly.

5. Admin actions:
   - Log into admin and create/edit/delete categories and products.
   - Attempt to delete a category that has products (should be prevented by DB protection).
# ecommerce
