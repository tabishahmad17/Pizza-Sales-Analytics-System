from django.db import models
from django.contrib.auth.models import User
from menu.models import Pizza
from decimal import Decimal

class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='cart')
    session_key = models.CharField(max_length=40, null=True, blank=True)
    discount_code = models.CharField(max_length=30, blank=True, null=True)
    discount_amount = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('0.00'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'cart'

    def __str__(self):
        return f"Cart #{self.id} ({self.user.username if self.user else self.session_key})"

    @property
    def raw_total(self):
        return sum((item.subtotal for item in self.items.all()), Decimal('0.00'))

    @property
    def total_price(self):
        total = self.raw_total - self.discount_amount
        return max(Decimal('0.00'), round(total, 2))

    @property
    def total_items(self):
        return sum(item.quantity for item in self.items.all())


class CartItem(models.Model):
    CRUST_CHOICES = (
        ('Hand Tossed', 'Hand Tossed'),
        ('Pan Crust', 'Pan Crust'),
        ('Thin & Crispy', 'Thin & Crispy'),
        ('Cheese Burst', 'Cheese Burst'),
    )

    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    pizza = models.ForeignKey(Pizza, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    crust_type = models.CharField(max_length=50, choices=CRUST_CHOICES, default='Hand Tossed')
    special_instructions = models.TextField(blank=True, null=True)

    class Meta:
        db_table = 'cart_items'

    def __str__(self):
        return f"{self.quantity} x {self.pizza.pizza_type.pizza_name} ({self.pizza.size}) - {self.crust_type}"

    @property
    def subtotal(self):
        extra = Decimal('2.50') if self.crust_type == 'Cheese Burst' else Decimal('0.00')
        return (self.pizza.price + extra) * self.quantity
