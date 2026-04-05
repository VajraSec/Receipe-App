from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator

# Create your models here.
class Receipe(models.Model):
    CATEGORY_CHOICES = [
        ('breakfast', 'Breakfast'),
        ('lunch', 'Lunch'),
        ('dinner', 'Dinner'),
        ('snack', 'Snack'),
        ('dessert', 'Dessert'),
        ('drink', 'Drink'),
    ]

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    receipe_name = models.CharField(max_length=100)
    receipe_description= models.TextField()
    receipe_image= models.ImageField(upload_to="receipe")
    receipe_view_count = models.IntegerField(default=1)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='dinner')
    cooking_time_minutes = models.PositiveIntegerField(default=30)
    is_public = models.BooleanField(default=True)
    favorites = models.ManyToManyField(User, related_name='favorite_receipes', blank=True)

    def favorite_count(self):
        return self.favorites.count()

    def review_count(self):
        return self.reviews.count()

    def average_rating(self):
        stats = self.reviews.aggregate(avg=models.Avg('rating'))
        return round(stats.get('avg') or 0, 1)

    def __str__(self):
        return self.receipe_name


class RecipeReview(models.Model):
    receipe = models.ForeignKey(Receipe, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('receipe', 'user')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.receipe.receipe_name} - {self.user.username} ({self.rating} stars)"

