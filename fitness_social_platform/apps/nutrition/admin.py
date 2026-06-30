from django.contrib import admin
from .models import FoodItem, FoodLog, UserNutritionGoal, Recipe

@admin.register(FoodItem)
class FoodItemAdmin(admin.ModelAdmin):
    list_display = ('name_en', 'name_bn', 'category', 'calories')
    list_filter = ('category', 'is_bangladeshi_food')
    search_fields = ('name_en', 'name_bn')

@admin.register(FoodLog)
class FoodLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'food_item', 'meal_type', 'log_date')
    list_filter = ('meal_type', 'log_date')

@admin.register(UserNutritionGoal)
class UserNutritionGoalAdmin(admin.ModelAdmin):
    list_display = ('user', 'target_calories')

@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'created_at')
    search_fields = ('title',)