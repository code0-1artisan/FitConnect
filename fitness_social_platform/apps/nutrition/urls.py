from django.urls import path
from . import views

urlpatterns = [
    # Food items
    path('foods/', views.FoodItemListView.as_view(), name='food-list'),
    path('foods/<int:pk>/', views.FoodItemDetailView.as_view(), name='food-detail'),
    path('foods/search/', views.FoodSearchView.as_view(), name='food-search'),
    path('foods/categories/', views.FoodCategoriesView.as_view(), name='food-categories'),
    path('foods/category/<str:category>/', views.FoodCategoryView.as_view(), name='food-category'),
    path('foods/bangladeshi/', views.BangladeshiFoodsView.as_view(), name='bangladeshi-foods'),
    
    # Food logs
    path('food-logs/', views.FoodLogListCreateView.as_view(), name='food-log-list'),
    path('food-logs/<int:pk>/', views.FoodLogDetailView.as_view(), name='food-log-detail'),
    path('food-logs/date/<str:date>/', views.DailyFoodLogView.as_view(), name='daily-food-logs'),
    path('food-logs/bulk-create/', views.BulkFoodLogCreateView.as_view(), name='bulk-food-log-create'),
    
    # Nutrition goals
    path('goals/', views.UserNutritionGoalView.as_view(), name='nutrition-goals'),
    path('goals/calculate/', views.calculate_nutrition_goals, name='calculate-goals'),
    path('goals/auto-set/', views.auto_set_goals, name='auto-set-goals'),
    
    # Daily summary
    path('daily-summary/', views.DailyNutritionSummaryView.as_view(), name='daily-summary'),
    path('weekly-summary/', views.WeeklyNutritionSummaryView.as_view(), name='weekly-summary'),
    path('monthly-summary/', views.MonthlyNutritionSummaryView.as_view(), name='monthly-summary'),
    
    # Recipes
    path('recipes/', views.RecipeListView.as_view(), name='recipe-list'),
    path('recipes/<int:pk>/', views.RecipeDetailView.as_view(), name='recipe-detail'),
    path('recipes/create/', views.RecipeCreateView.as_view(), name='recipe-create'),
    path('recipes/<int:pk>/update/', views.RecipeUpdateView.as_view(), name='recipe-update'),
    path('recipes/<int:pk>/delete/', views.RecipeDeleteView.as_view(), name='recipe-delete'),
    path('recipes/search/', views.RecipeSearchView.as_view(), name='recipe-search'),
    path('recipes/my-recipes/', views.MyRecipesView.as_view(), name='my-recipes'),
    
    # Favorites
    path('favorites/foods/', views.FavoriteFoodsView.as_view(), name='favorite-foods'),
    path('favorites/recipes/', views.FavoriteRecipesView.as_view(), name='favorite-recipes'),
    path('favorites/foods/<int:food_id>/toggle/', views.toggle_favorite_food, name='toggle-favorite-food'),
    path('favorites/recipes/<int:recipe_id>/toggle/', views.toggle_favorite_recipe, name='toggle-favorite-recipe'),
]