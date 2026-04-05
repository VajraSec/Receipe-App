from django.contrib import admin
from .models import Receipe, RecipeReview


@admin.register(Receipe)
class ReceipeAdmin(admin.ModelAdmin):
	list_display = (
		'id',
		'receipe_name',
		'user',
		'category',
		'cooking_time_minutes',
		'is_public',
		'receipe_view_count',
	)
	list_filter = ('category', 'is_public')
	search_fields = ('receipe_name', 'receipe_description', 'user__username')


@admin.register(RecipeReview)
class RecipeReviewAdmin(admin.ModelAdmin):
	list_display = ('id', 'receipe', 'user', 'rating', 'created_at')
	list_filter = ('rating', 'created_at')
	search_fields = ('receipe__receipe_name', 'user__username', 'comment')
