from decimal import Decimal
import random
import requests
from urllib.parse import quote_plus
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils.text import slugify

from products.models import Category, Product


class Command(BaseCommand):
    help = 'Seed the store with realistic dummy categories and products (with placeholder images)'

    CATEGORIES = [
        ('Electronics', 'electronics'),
        ('Clothing', 'clothing'),
        ('Home & Kitchen', 'home-kitchen'),
        ('Books', 'books'),
        ('Sports', 'sports'),
    ]

    SAMPLE_NAMES = {
        'electronics': [
            'Samsung Galaxy S24', 'Apple iPhone 15', 'Sony WH-1000XM5', 'Dell XPS 13', 'Canon EOS R10',
            'Google Pixel 8', 'Bose QuietComfort 45', 'Amazon Echo Dot', 'GoPro HERO11', 'Microsoft Surface Pro'
        ],
        'clothing': [
            'Nike Air Max 270', "Levi's 501 Original Jeans", 'Adidas Ultraboost', 'Patagonia Down Sweater',
            'Uniqlo Supima Cotton Tee', 'Hugo Boss Polo', 'Zara Classic Blazer', 'Under Armour Hoodie', 'Puma Runner', 'The North Face Parka'
        ],
        'home-kitchen': [
            'Instant Pot Duo 7-in-1', 'Dyson V11 Vacuum', 'Ninja Air Fryer', 'KitchenAid Artisan Mixer',
            'Breville Espresso Machine', 'Philips Hue Starter Kit', 'Le Creuset Dutch Oven', 'Ooni Pizza Oven', 'Eureka Coffee Grinder', 'Smeg Toaster'
        ],
        'books': [
            'The Pragmatic Programmer', 'Clean Code', 'Atomic Habits', 'Deep Work', 'The Lean Startup',
            'Educated', 'Sapiens', 'The Midnight Library', 'Dune', '1984'
        ],
        'sports': [
            'Wilson Tennis Racket', 'Adidas Soccer Ball', 'Yonex Badminton Set', 'Fitbit Charge 5',
            'Garmin Forerunner', 'Rogue Kettlebell', 'TRX Suspension Trainer', 'Spalding Basketball', 'Mountain Bike Helmet', 'Yoga Mat'
        ],
    }

    def handle(self, *args, **options):
        self.stdout.write('Seeding categories and products...')

        for name, slug in self.CATEGORIES:
            cat, created = Category.objects.get_or_create(name=name, slug=slug)
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created category: {name}'))

            base_names = self.SAMPLE_NAMES.get(slug, [])
            # Ensure at least 10 products per category
            for i in range(1, 11):
                title = base_names[(i - 1) % len(base_names)]
                # Add suffix to ensure uniqueness
                unique_title = f"{title} ({i})"
                price = Decimal(str(round(random.uniform(10.0, 1500.0), 2)))
                stock = random.randint(5, 200)
                description = f"{unique_title} — high quality, reliable and well-reviewed. Perfect for everyday use.\nSpecifications and details available in the description." 

                prod, created = Product.objects.get_or_create(
                    name=unique_title,
                    category=cat,
                    defaults={
                        'price': price,
                        'stock': stock,
                        'description': description,
                        'is_active': True,
                    }
                )

                if created:
                    # Download image from loremflickr (keyworded by category or product name) and save into MEDIA_ROOT via ImageField
                    keyword = cat.name or prod.name
                    safe_kw = quote_plus(keyword)
                    image_url = f'https://loremflickr.com/300/300/{safe_kw}'
                    try:
                        resp = requests.get(image_url, timeout=10)
                        if resp.status_code == 200:
                            ext = 'jpg'
                            filename = f"{slugify(prod.name)}-{i}.{ext}"
                            prod.image.save(filename, ContentFile(resp.content), save=True)
                        else:
                            # fallback to storing the remote URL string if download fails
                            prod.image = image_url
                            prod.save()
                    except Exception:
                        prod.image = image_url
                        prod.save()
                    self.stdout.write(self.style.SUCCESS(f'Created product: {prod.name} (category={cat.slug})'))

        self.stdout.write(self.style.SUCCESS('Store seeding complete.'))
