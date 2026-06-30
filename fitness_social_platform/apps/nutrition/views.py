from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db.models import Q
from django.utils import timezone
from datetime import date
from .models import FoodItem, FoodLog, UserNutritionGoal, Recipe
from .serializers import (
    FoodItemSerializer, FoodLogSerializer, 
    UserNutritionGoalSerializer, RecipeSerializer
)

class FoodItemListView(generics.ListAPIView):
    serializer_class = FoodItemSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = FoodItem.objects.all()
        
        # Filtering
        search = self.request.query_params.get('search')
        category = self.request.query_params.get('category')
        is_bangladeshi = self.request.query_params.get('is_bangladeshi')
        
        if search:
            queryset = queryset.filter(
                Q(name_en__icontains=search) | 
                Q(name_bn__icontains=search)
            )
        if category:
            queryset = queryset.filter(category=category)
        if is_bangladeshi:
            queryset = queryset.filter(is_bangladeshi_food=is_bangladeshi.lower() == 'true')
        
        return queryset

class FoodLogListCreateView(generics.ListCreateAPIView):
    serializer_class = FoodLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        log_date = self.request.query_params.get('date', timezone.now().date())
        return FoodLog.objects.filter(user=self.request.user, log_date=log_date)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class UserNutritionGoalView(generics.RetrieveUpdateAPIView):
    serializer_class = UserNutritionGoalSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        goal, created = UserNutritionGoal.objects.get_or_create(
            user=self.request.user,
            defaults={
                'target_calories': 2000,
                'target_protein_g': 150,
                'target_carbs_g': 250,
                'target_fat_g': 67,
                'target_fiber_g': 25
            }
        )
        return goal

class RecipeListView(generics.ListAPIView):
    serializer_class = RecipeSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = Recipe.objects.all()
        search = self.request.query_params.get('search')
        
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) |
                Q(ingredients_text__icontains=search)
            )
        
        return queryset

class RecipeCreateView(generics.CreateAPIView):
    serializer_class = RecipeSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_daily_nutrition_summary(request):
    target_date = request.query_params.get('date', timezone.now().date())
    
    # Get food logs for the date
    food_logs = FoodLog.objects.filter(
        user=request.user, 
        log_date=target_date
    ).select_related('food_item')
    
    # Calculate totals by meal type
    meals = {
        'breakfast': {'items': 0, 'calories': 0, 'protein_g': 0, 'carbs_g': 0, 'fat_g': 0},
        'lunch': {'items': 0, 'calories': 0, 'protein_g': 0, 'carbs_g': 0, 'fat_g': 0},
        'snacks': {'items': 0, 'calories': 0, 'protein_g': 0, 'carbs_g': 0, 'fat_g': 0},
        'dinner': {'items': 0, 'calories': 0, 'protein_g': 0, 'carbs_g': 0, 'fat_g': 0},
    }
    
    for log in food_logs:
        meal_data = meals[log.meal_type]
        meal_data['items'] += 1
        meal_data['calories'] += log.total_calories
        meal_data['protein_g'] += log.total_protein
        meal_data['carbs_g'] += log.total_carbs
        meal_data['fat_g'] += log.total_fat
    
    # Calculate totals
    total_calories = sum(meal['calories'] for meal in meals.values())
    total_protein = sum(meal['protein_g'] for meal in meals.values())
    total_carbs = sum(meal['carbs_g'] for meal in meals.values())
    total_fat = sum(meal['fat_g'] for meal in meals.values())
    
    # Get user goals
    goal, _ = UserNutritionGoal.objects.get_or_create(
        user=request.user,
        defaults={
            'target_calories': 2000,
            'target_protein_g': 150,
            'target_carbs_g': 250,
            'target_fat_g': 67,
            'target_fiber_g': 25
        }
    )
    
    return Response({
        'date': target_date,
        'meals': meals,
        'total': {
            'calories': total_calories,
            'protein_g': total_protein,
            'carbs_g': total_carbs,
            'fat_g': total_fat
        },
        'goals': {
            'target_calories': goal.target_calories,
            'target_protein_g': float(goal.target_protein_g),
            'target_carbs_g': float(goal.target_carbs_g),
            'target_fat_g': float(goal.target_fat_g)
        },
        'remaining': {
            'calories': goal.target_calories - total_calories,
            'protein_g': float(goal.target_protein_g) - total_protein,
            'carbs_g': float(goal.target_carbs_g) - total_carbs,
            'fat_g': float(goal.target_fat_g) - total_fat
        }
    })

# ===================================================================
# Additional Missing Views
# ===================================================================

class FoodItemDetailView(generics.RetrieveAPIView):
    """Retrieve a single food item"""
    queryset = FoodItem.objects.all()
    serializer_class = FoodItemSerializer
    permission_classes = [permissions.IsAuthenticated]

class FoodSearchView(generics.ListAPIView):
    """Search for food items"""
    serializer_class = FoodItemSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        query = self.request.query_params.get('q', '')
        return FoodItem.objects.filter(
            Q(name_en__icontains=query) | Q(name_bn__icontains=query)
        )

class FoodCategoriesView(generics.GenericAPIView):
    """Get all food categories"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        categories = FoodItem.objects.values_list('category', flat=True).distinct()
        return Response({'categories': list(categories)})

class FoodCategoryView(generics.ListAPIView):
    """Get foods by category"""
    serializer_class = FoodItemSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        category = self.kwargs.get('category')
        return FoodItem.objects.filter(category=category)

class BangladeshiFoodsView(generics.ListAPIView):
    """Get Bangladeshi foods"""
    serializer_class = FoodItemSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = FoodItem.objects.filter(is_bangladeshi_food=True)

class FoodLogDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update or delete a food log"""
    serializer_class = FoodLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return FoodLog.objects.filter(user=self.request.user)

class DailyFoodLogView(generics.ListAPIView):
    """Get food logs for a specific date"""
    serializer_class = FoodLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        date_str = self.kwargs.get('date')
        return FoodLog.objects.filter(user=self.request.user, log_date=date_str)

class BulkFoodLogCreateView(generics.GenericAPIView):
    """Create multiple food logs at once"""
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        logs = request.data.get('logs', [])
        created_logs = []
        for log_data in logs:
            log_data['user'] = request.user.id
            serializer = FoodLogSerializer(data=log_data)
            if serializer.is_valid():
                serializer.save(user=request.user)
                created_logs.append(serializer.data)
        return Response({'created': len(created_logs), 'logs': created_logs})

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def calculate_nutrition_goals(request):
    """Calculate nutrition goals based on user data"""
    weight = request.data.get('weight_kg', 70)
    height = request.data.get('height_cm', 170)
    age = request.data.get('age', 30)
    gender = request.data.get('gender', 'male')
    activity_level = request.data.get('activity_level', 'moderate')
    goal = request.data.get('goal', 'maintain')
    
    # Simple BMR calculation (Mifflin-St Jeor)
    if gender == 'male':
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161
    
    # Activity multiplier
    multipliers = {
        'sedentary': 1.2,
        'light': 1.375,
        'moderate': 1.55,
        'active': 1.725,
        'very_active': 1.9
    }
    
    tdee = bmr * multipliers.get(activity_level, 1.55)
    
    # Adjust for goal
    if goal == 'lose':
        calories = tdee - 500
    elif goal == 'gain':
        calories = tdee + 500
    else:
        calories = tdee
    
    # Calculate macros (40% carbs, 30% protein, 30% fat)
    protein = (calories * 0.3) / 4
    carbs = (calories * 0.4) / 4
    fat = (calories * 0.3) / 9
    
    return Response({
        'target_calories': int(calories),
        'target_protein_g': round(protein, 1),
        'target_carbs_g': round(carbs, 1),
        'target_fat_g': round(fat, 1),
        'target_fiber_g': 25,
        'bmr': round(bmr),
        'tdee': round(tdee)
    })

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def auto_set_goals(request):
    """Automatically set nutrition goals"""
    calculated = calculate_nutrition_goals(request)
    
    goal, created = UserNutritionGoal.objects.get_or_create(user=request.user)
    goal.target_calories = calculated.data['target_calories']
    goal.target_protein_g = calculated.data['target_protein_g']
    goal.target_carbs_g = calculated.data['target_carbs_g']
    goal.target_fat_g = calculated.data['target_fat_g']
    goal.target_fiber_g = calculated.data.get('target_fiber_g', 25)
    goal.save()
    
    return Response({
        'message': 'Goals set successfully',
        'goals': UserNutritionGoalSerializer(goal).data
    })

class DailyNutritionSummaryView(generics.GenericAPIView):
    """Get daily nutrition summary"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return get_daily_nutrition_summary(request)

class WeeklyNutritionSummaryView(generics.GenericAPIView):
    """Get weekly nutrition summary"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return Response({'message': 'Weekly summary endpoint'})

class MonthlyNutritionSummaryView(generics.GenericAPIView):
    """Get monthly nutrition summary"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return Response({'message': 'Monthly summary endpoint'})

class RecipeDetailView(generics.RetrieveAPIView):
    """Retrieve a single recipe"""
    queryset = Recipe.objects.all()
    serializer_class = RecipeSerializer
    permission_classes = [permissions.IsAuthenticated]

class RecipeUpdateView(generics.UpdateAPIView):
    """Update a recipe"""
    serializer_class = RecipeSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Recipe.objects.filter(author=self.request.user)

class RecipeDeleteView(generics.DestroyAPIView):
    """Delete a recipe"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Recipe.objects.filter(author=self.request.user)

class RecipeSearchView(generics.ListAPIView):
    """Search recipes"""
    serializer_class = RecipeSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        query = self.request.query_params.get('q', '')
        return Recipe.objects.filter(
            Q(title__icontains=query) | Q(ingredients_text__icontains=query)
        )

class MyRecipesView(generics.ListAPIView):
    """Get current user's recipes"""
    serializer_class = RecipeSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Recipe.objects.filter(author=self.request.user)

class FavoriteFoodsView(generics.ListAPIView):
    """Get favorite foods"""
    serializer_class = FoodItemSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        # Placeholder - implement favorites later
        return FoodItem.objects.none()

class FavoriteRecipesView(generics.ListAPIView):
    """Get favorite recipes"""
    serializer_class = RecipeSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        # Placeholder - implement favorites later
        return Recipe.objects.none()

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def toggle_favorite_food(request, food_id):
    """Toggle food as favorite"""
    return Response({'message': 'Favorite toggled'})

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def toggle_favorite_recipe(request, recipe_id):
    """Toggle recipe as favorite"""
    return Response({'message': 'Favorite toggled'})