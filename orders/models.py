from django.db import models
from django.contrib.auth.models import User
from menu.models import Pizza
from decimal import Decimal
import datetime

class Order(models.Model):
    STATUS_CHOICES = (
        ('Pending', 'Order Placed'),
        ('Preparing', 'Preparing in Oven'),
        ('Out for Delivery', 'Out for Delivery'),
        ('Completed', 'Delivered'),
        ('Cancelled', 'Cancelled'),
    )

    order_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders')
    order_date = models.DateField(default=datetime.date.today)
    order_time = models.TimeField(default=datetime.time(12, 0, 0))
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    discount_amount = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('0.00'))
    estimated_delivery_minutes = models.IntegerField(default=30)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='Pending')
    customer_name = models.CharField(max_length=100, blank=True, null=True)
    customer_email = models.EmailField(blank=True, null=True)
    customer_phone = models.CharField(max_length=20, blank=True, null=True)
    delivery_address = models.TextField(blank=True, null=True)

    class Meta:
        db_table = 'orders'
        ordering = ['-order_date', '-order_time']
        verbose_name = 'Order'
        verbose_name_plural = 'Orders'

    def __str__(self):
        return f"Order #{self.order_id} - {self.status}"


class OrderDetail(models.Model):
    order_details_id = models.AutoField(primary_key=True)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='details', db_column='order_id')
    pizza = models.ForeignKey(Pizza, on_delete=models.CASCADE, related_name='order_details', db_column='pizza_id')
    quantity = models.IntegerField(default=1)
    crust_type = models.CharField(max_length=50, default='Hand Tossed')
    special_instructions = models.TextField(blank=True, null=True)

    class Meta:
        db_table = 'order_details'
        verbose_name = 'Order Detail'
        verbose_name_plural = 'Order Details'

    def __str__(self):
        return f"Detail #{self.order_details_id} (Order #{self.order.order_id})"

    @property
    def item_total(self):
        extra = Decimal('2.50') if self.crust_type == 'Cheese Burst' else Decimal('0.00')
        return (self.pizza.price + extra) * self.quantity


class Payment(models.Model):
    payment_id = models.AutoField(primary_key=True)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='payments', db_column='order_id')
    payment_method = models.CharField(max_length=50)
    payment_status = models.CharField(max_length=30, default='Completed')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'payments'
        ordering = ['-payment_date']
        verbose_name = 'Payment'
        verbose_name_plural = 'Payments'

    def __str__(self):
        return f"Payment #{self.payment_id} for Order #{self.order.order_id} (${self.amount})"
