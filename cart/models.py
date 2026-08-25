from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone

from products.models import Product


class Cart(models.Model):
	user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.CASCADE, related_name='carts')
	session_key = models.CharField(max_length=40, null=True, blank=True, db_index=True)
	created_at = models.DateTimeField(auto_now_add=True)

	def __str__(self):
		if self.user:
			return f"Cart(user={self.user})"
		return f"Cart(session={self.session_key})"


class CartItem(models.Model):
	cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
	product = models.ForeignKey(Product, on_delete=models.PROTECT)
	quantity = models.PositiveIntegerField(default=1)

	class Meta:
		unique_together = (('cart', 'product'),)

	def clean(self):
		# quantity must be at least 1 and not exceed stock
		if self.quantity < 1:
			raise ValidationError({'quantity': 'Quantity must be at least 1.'})
		if self.product and self.quantity > self.product.stock:
			raise ValidationError({'quantity': 'Quantity cannot exceed available stock.'})

	def save(self, *args, **kwargs):
		self.full_clean()
		super().save(*args, **kwargs)

	def subtotal(self):
		return self.product.price * self.quantity

	def __str__(self):
		return f"{self.product.name} x {self.quantity}"
