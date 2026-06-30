from django.db import models
from apps.users.models import User

class FoodItem(models.Model):
    CATEGORIES = [
        ('rice_grain', 'Rice & Grains'),
        ('fish', 'Fish'),
        ('meat', 'Meat'),
        ('vegetables', 'Vegetables'),
        ('fruits', 'Fruits'),
        ('dairy', 'Dairy'),
        ('snacks', 'Snacks'),
        ('street_food', 'Street Food'),
        ('sweets', 'Sweets'),
        ('beverages', 'Beverages'),
    ]
    
    # Bilingual names
    name_bn = models.CharField(max_length=200)
    name_en = models.CharField(max_length=200)
    
    category = models.CharField(max_length=15, choices=CATEGORIES)
    is_bangladeshi_food = models.BooleanField(default=True)
    
    # Serving information
    serving_size_info = models.CharField(max_length=100, blank=True)
    serving_size_info_bn = models.CharField(max_length=100, blank=True)
    serving_size_grams = models.DecimalField(max_digits=7, decimal_places=2)
    
    # Nutritional data (per serving)
    calories = models.DecimalField(max_digits=7, decimal_places=2)
    protein_g = models.DecimalField(max_digits=6, decimal_places=2)
    carbs_g = models.DecimalField(max_digits=6, decimal_places=2)
    fat_g = models.DecimalField(max_digits=6, decimal_places=2)
    fiber_g = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    sugar_g = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    sodium_mg = models.DecimalField(max_digits=7, decimal_places=2, default=0)
    
    # Meta
    image = models.ImageField(upload_to='foods/', blank=True, null=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'nutrition_fooditem'

class FoodLog(models.Model):
    MEAL_TYPES = [
        ('breakfast', 'Breakfast'),
        ('lunch', 'Lunch'),
        ('snacks', 'Snacks'),
        ('dinner', 'Dinner'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='food_logs')
    food_item = models.ForeignKey(FoodItem, on_delete=models.CASCADE)
    quantity = models.DecimalField(max_digits=6, decimal_places=2, default=1.0)
    meal_type = models.CharField(max_length=10, choices=MEAL_TYPES)
    log_date = models.DateField()
    log_time = models.TimeField(auto_now_add=True)
    notes = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'nutrition_foodlog'
    
    @property
    def total_calories(self):
        return float(self.food_item.calories) * float(self.quantity)
    
    @property
    def total_protein(self):
        return float(self.food_item.protein_g) * float(self.quantity)
    
    @property
    def total_carbs(self):
        return float(self.food_item.carbs_g) * float(self.quantity)
    
    @property
    def total_fat(self):
        return float(self.food_item.fat_g) * float(self.quantity)

class UserNutritionGoal(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='nutrition_goals')
    target_calories = models.IntegerField()
    target_protein_g = models.DecimalField(max_digits=6, decimal_places=2)
    target_carbs_g = models.DecimalField(max_digits=6, decimal_places=2)
    target_fat_g = models.DecimalField(max_digits=6, decimal_places=2)
    target_fiber_g = models.DecimalField(max_digits=6, decimal_places=2, default=25)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'nutrition_usernutritiongoal'

class Recipe(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recipes')
    title = models.CharField(max_length=200)
    ingredients_text = models.TextField()
    instructions_text = models.TextField()
    prep_time_minutes = models.IntegerField(blank=True, null=True)
    cook_time_minutes = models.IntegerField(blank=True, null=True)
    servings = models.IntegerField(default=1)
    total_calories = models.IntegerField(blank=True, null=True)
    image = models.ImageField(upload_to='recipes/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'nutrition_recipe'