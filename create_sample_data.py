# Create sample categories and products for development/testing
# Usage: py -3 -c "import os; os.environ.setdefault('DJANGO_SETTINGS_MODULE','ecommerce.settings'); import django; django.setup(); exec(open('create_sample_data.py').read())"

from django.utils.text import slugify
from products.models import Category, Product

cats = ['Electronics', 'Clothing', 'Home']
created_cats = []
for name in cats:
    slug = slugify(name)
    c, created = Category.objects.get_or_create(name=name, slug=slug)
    created_cats.append(c)
    if created:
        print('Created category', name)

# Create sample products
sample_products = [
    {'name': 'Smartphone X100', 'price': '399.99', 'stock': 10, 'category': 'Electronics'},
    {'name': 'Laptop Pro 15', 'price': '1299.00', 'stock': 5, 'category': 'Electronics'},
    {'name': 'Cotton T-Shirt', 'price': '19.99', 'stock': 50, 'category': 'Clothing'},
    {'name': 'Blender 3000', 'price': '89.50', 'stock': 20, 'category': 'Home'},
    {'name': 'Jeans Regular Fit', 'price': '49.99', 'stock': 30, 'category': 'Clothing'},
]

for p in sample_products:
    cat = Category.objects.get(name=p['category'])
    prod, created = Product.objects.get_or_create(
        name=p['name'],
        defaults={
            'price': p['price'],
            'stock': p['stock'],
            'category': cat,
            'description': p['name'],
        }
    )
    if created:
        prod.save()
        print('Created product', prod.name)

print('Sample data creation complete.')
