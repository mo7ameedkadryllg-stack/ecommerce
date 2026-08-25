from django.core.management.base import BaseCommand
from products.models import Product


class Command(BaseCommand):
    help = 'Print first N Product image URLs (local or fallback) for verification'

    def add_arguments(self, parser):
        parser.add_argument('n', type=int, nargs='?', default=10, help='Number of product images to print')

    def handle(self, *args, **options):
        n = options.get('n', 10)
        qs = Product.objects.all()[:n]
        if not qs:
            self.stdout.write('No products found.')
            return

        for p in qs:
            url = None
            try:
                if p.image and getattr(p.image, 'url', None):
                    url = p.image.url
            except Exception:
                url = None

            if not url and getattr(p, 'image_url', None):
                url = p.image_url

            if not url:
                url = f"(no image) fallback: https://loremflickr.com/300/300/{p.category.name if p.category else p.name}"

            self.stdout.write(f'{p.pk}: {p.name} -> {url}')
