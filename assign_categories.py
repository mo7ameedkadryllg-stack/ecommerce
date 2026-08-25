# One-off script to assign products to categories
# Usage: py -3 manage.py shell < assign_categories.py

from products.models import Product, Category
from django.db import transaction

cats = list(Category.objects.all())
if not cats:
    print('No categories found. Create categories first and rerun this script.')
else:
    updated = 0
    with transaction.atomic():
        for p in Product.objects.select_for_update().all():
            best = None
            slug = (p.slug or '')
            name = (p.name or '')
            # Prefer matching by category.slug in product.slug
            for c in cats:
                if c.slug and c.slug in slug:
                    best = c
                    break
            # Otherwise match by category.name in product.name (case-insensitive)
            if not best:
                lname = name.lower()
                for c in cats:
                    if c.name and c.name.lower() in lname:
                        best = c
                        break
            if best:
                try:
                    if getattr(p, 'category_id', None) != best.id:
                        p.category = best
                        p.save(update_fields=['category'])
                        updated += 1
                        print(f'Updated Product id={p.id} -> Category {best.name}')
                except Exception as e:
                    print('Error updating product', p.id, e)
    print('Done. Updated', updated, 'products.')
