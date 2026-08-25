from django import forms
from .models import Category


ORDER_CHOICES = [
    ('', 'Default'),
    ('price_asc', 'Price: Low to High'),
    ('price_desc', 'Price: High to Low'),
    ('name_asc', 'Name: A-Z'),
    ('name_desc', 'Name: Z-A'),
]


class SearchForm(forms.Form):
    q = forms.CharField(required=False, label='Search')


class FilterForm(forms.Form):
    category = forms.ChoiceField(required=False)
    price_min = forms.DecimalField(required=False, decimal_places=2, max_digits=10)
    price_max = forms.DecimalField(required=False, decimal_places=2, max_digits=10)
    ordering = forms.ChoiceField(required=False, choices=ORDER_CHOICES)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        categories = [('', 'All categories')] + [(c.slug, c.name) for c in Category.objects.all()]
        self.fields['category'].choices = categories
from django import forms


class ProductFilterForm(forms.Form):
    q = forms.CharField(required=False, label='Search')
    category = forms.CharField(required=False)
    min_price = forms.DecimalField(required=False, decimal_places=2, max_digits=10)
    max_price = forms.DecimalField(required=False, decimal_places=2, max_digits=10)
