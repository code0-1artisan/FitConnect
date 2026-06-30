from rest_framework import serializers
from .models import FoodItem, FoodLog, UserNutritionGoal, Recipe
from apps.users.serializers import UserSerializer

class FoodItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = FoodItem
        fields = '__all__'

class FoodLogSerializer(serializers.ModelSerializer):
    food_item = FoodItemSerializer(read_only=True)
    food_item_id = serializers.PrimaryKeyRelatedField(
        queryset=FoodItem.objects.all(), 
        source='food_item', 
        write_only=True
    )
    total_calories = serializers.ReadOnlyField()
    total_protein = serializers.ReadOnlyField()
    total_carbs = serializers.ReadOnlyField()
    total_fat = serializers.ReadOnlyField()
    
    class Meta:
        model = FoodLog
        fields = '__all__'
        read_only_fields = ('user', 'created_at')

class UserNutritionGoalSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserNutritionGoal
        fields = '__all__'
        read_only_fields = ('user', 'created_at', 'updated_at')

class RecipeSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    
    class Meta:
        model = Recipe
        fields = '__all__'
        read_only_fields = ('author', 'created_at', 'updated_at')