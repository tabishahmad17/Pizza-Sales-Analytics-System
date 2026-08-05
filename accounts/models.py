from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    CRUST_CHOICES = (
        ('Hand Tossed', 'Hand Tossed'),
        ('Pan Crust', 'Pan Crust'),
        ('Thin & Crispy', 'Thin & Crispy'),
        ('Cheese Burst', 'Cheese Burst'),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    favorite_pizza_category = models.CharField(max_length=50, blank=True, null=True)
    preferred_crust = models.CharField(max_length=30, choices=CRUST_CHOICES, default='Hand Tossed')
    loyalty_points = models.IntegerField(default=50)

    def __str__(self):
        return f"Profile of {self.user.username} ({self.loyalty_points} Points)"


class Address(models.Model):
    address_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='addresses', db_column='user_id')
    house_no = models.CharField(max_length=50, blank=True, null=True)
    street = models.CharField(max_length=100, blank=True, null=True)
    city = models.CharField(max_length=50, blank=True, null=True)
    state = models.CharField(max_length=50, blank=True, null=True)
    pincode = models.CharField(max_length=10, blank=True, null=True)

    class Meta:
        db_table = 'addresses'
        verbose_name = 'Address'
        verbose_name_plural = 'Addresses'

    def __str__(self):
        return f"{self.house_no}, {self.street}, {self.city} - {self.pincode}"
