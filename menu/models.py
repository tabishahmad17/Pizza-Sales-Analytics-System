from django.db import models
from django.contrib.auth.models import User

class PizzaType(models.Model):
    pizza_type_id = models.CharField(max_length=50, primary_key=True)
    pizza_name = models.CharField(max_length=100)
    pizza_category = models.CharField(max_length=50)
    ingredients = models.TextField()
    description = models.TextField(blank=True, null=True)
    image_url = models.CharField(max_length=500, blank=True, null=True)

    class Meta:
        db_table = 'pizza_types'
        verbose_name = 'Pizza Type'
        verbose_name_plural = 'Pizza Types'

    def __str__(self):
        return self.pizza_name

    @property
    def average_rating(self):
        reviews = self.reviews.all()
        if reviews.exists():
            return round(sum(r.rating for r in reviews) / len(reviews), 1)
        return 5.0


class Pizza(models.Model):
    pizza_id = models.CharField(max_length=50, primary_key=True)
    pizza_type = models.ForeignKey(PizzaType, on_delete=models.CASCADE, related_name='pizzas', db_column='pizza_type_id')
    size = models.CharField(max_length=10)
    price = models.DecimalField(max_digits=6, decimal_places=2)

    class Meta:
        db_table = 'pizzas'
        verbose_name = 'Pizza'
        verbose_name_plural = 'Pizzas'

    def __str__(self):
        return f"{self.pizza_type.pizza_name} ({self.size}) - ${self.price}"


class Review(models.Model):
    review_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews', db_column='user_id')
    pizza_type = models.ForeignKey(PizzaType, on_delete=models.CASCADE, related_name='reviews', db_column='pizza_type_id')
    rating = models.IntegerField(default=5)
    review = models.TextField(blank=True, null=True)
    review_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'reviews'
        ordering = ['-review_date']
        verbose_name = 'Review'
        verbose_name_plural = 'Reviews'

    def __str__(self):
        return f"Review #{self.review_id} by {self.user.username} ({self.rating} Stars)"
