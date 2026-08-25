from django.core.management.base import BaseCommand

from products.models import Product, Category


class Command(BaseCommand):
    help = 'Delete all Product and Category records from the database.'

    def handle(self, *args, **options):
        Product.objects.all().delete()
        Category.objects.all().delete()
        self.stdout.write(self.style.SUCCESS('Database cleared successfully.'))
