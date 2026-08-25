from decimal import Decimal
import random
import requests
from urllib.parse import quote_plus
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from products.models import Category, Product


class Command(BaseCommand):
    help = 'Seed sample categories and products for development'

    def handle(self, *args, **options):
        self.stdout.write('Seeding categories and products...')

        categories = [
            {'name': 'Electronics', 'slug': 'electronics'},
            {'name': 'Clothing', 'slug': 'clothing'},
            {'name': 'Home & Kitchen', 'slug': 'home-kitchen'},
        ]

        for c in categories:
            cat, created = Category.objects.get_or_create(name=c['name'], slug=c['slug'])
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created category: {cat.name}'))

        products_by_category = {
            'electronics': [
                {'name': 'Samsung Galaxy S24', 'price': 899.00, 'stock': 25, 'description': 'Latest Samsung flagship with stunning display and camera.'},
                {'name': 'Apple iPhone 15', 'price': 999.00, 'stock': 20, 'description': 'Apple iPhone with powerful A-series chip and refined design.'},
                {'name': 'Sony WH-1000XM5', 'price': 349.99, 'stock': 40, 'description': 'Industry-leading noise cancelling headphones.'},
                {'name': 'Dell XPS 13', 'price': 1199.00, 'stock': 10, 'description': 'Premium ultraportable laptop with crisp display.'},
                {'name': 'Canon EOS R10', 'price': 979.00, 'stock': 8, 'description': 'Compact mirrorless camera for enthusiasts.'},
            ],
            'clothing': [
                {'name': 'Nike Air Max 270', 'price': 159.99, 'stock': 60, 'description': 'Comfortable and stylish sneakers with visible Air cushioning.'},
                {'name': 'Adidas Ultraboost', 'price': 179.99, 'stock': 50, 'description': 'Responsive running shoes with Boost technology.'},
                {'name': "Levi's 501 Original Jeans", 'price': 89.50, 'stock': 100, 'description': 'Classic straight-fit denim that never goes out of style.'},
                {'name': 'Patagonia Down Sweater', 'price': 249.00, 'stock': 15, 'description': 'Lightweight, warm down jacket for layering.'},
                {'name': 'Uniqlo Supima Cotton Tee', 'price': 19.90, 'stock': 200, 'description': 'Soft premium-cotton tee for everyday wear.'},
            ],
            'home-kitchen': [
                {'name': 'Instant Pot Duo 7-in-1', 'price': 129.99, 'stock': 35, 'description': 'Multi-use programmable pressure cooker.'},
                {'name': 'Dyson V11 Vacuum', 'price': 599.99, 'stock': 12, 'description': 'Powerful cordless vacuum with intelligent cleaning modes.'},
                {'name': 'Ninja Air Fryer', 'price': 119.99, 'stock': 40, 'description': 'Air fryer for crisp, healthier frying.'},
                {'name': 'KitchenAid Artisan Mixer', 'price': 379.00, 'stock': 7, 'description': 'Iconic stand mixer for home baking.'},
                {'name': 'Breville Espresso Machine', 'price': 699.00, 'stock': 5, 'description': 'Barista-quality espresso at home.'},
            ],
        }

        created_count = 0
        for slug, items in products_by_category.items():
            try:
                cat = Category.objects.get(slug=slug)
            except Category.DoesNotExist:
                self.stderr.write(self.style.ERROR(f'Category {slug} not found, skipping'))
                continue

            for idx, p in enumerate(items, start=1):
                # Build a category/product-keyed loremflickr URL for more relevant images
                keyword = cat.name or p['name']
                safe_kw = quote_plus(keyword)
                image_url = f'https://loremflickr.com/300/300/{safe_kw}'
                defaults = {
                    'price': Decimal(str(p['price'])),
                    'stock': p['stock'],
                    'description': p['description'] + f"\n\nImage: {image_url}",
                    'is_active': True,
                }
                prod, created = Product.objects.get_or_create(name=p['name'], category=cat, defaults=defaults)
                if created:
                    try:
                        resp = requests.get(image_url, timeout=10)
                        if resp.status_code == 200:
                            ext = 'jpg'
                            filename = f"{slugify(prod.name)}-{idx}.{ext}"
                            prod.image.save(filename, ContentFile(resp.content), save=True)
                        else:
                            prod.image_url = image_url
                            prod.save()
                    except Exception:
                        # fallback: save external URL to `image_url` field
                        prod.image_url = image_url
                        prod.save()
                    self.stdout.write(self.style.SUCCESS(f'Created product: {prod.name}'))
                    created_count += 1

        self.stdout.write(self.style.SUCCESS(f'Seeding complete. {created_count} products created.'))
