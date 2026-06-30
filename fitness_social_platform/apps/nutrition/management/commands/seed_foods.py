from django.core.management.base import BaseCommand
from apps.nutrition.models import FoodItem

class Command(BaseCommand):
    help = 'Seed Bangladeshi food database'
    
    def handle(self, *args, **options):
        foods = [
            {
                'name_bn': 'ভাত',
                'name_en': 'Steamed Rice',
                'category': 'rice_grain',
                'serving_size_info': '1 cup',
                'serving_size_info_bn': '১ কাপ',
                'serving_size_grams': 158,
                'calories': 205,
                'protein_g': 4.2,
                'carbs_g': 44.5,
                'fat_g': 0.4,
                'fiber_g': 0.6,
                'is_bangladeshi_food': True
            },
            {
                'name_bn': 'রুই মাছ ভাজা',
                'name_en': 'Fried Rui Fish',
                'category': 'fish',
                'serving_size_info': '1 piece (100g)',
                'serving_size_info_bn': '১ টুকরা (১০০ গ্রাম)',
                'serving_size_grams': 100,
                'calories': 230,
                'protein_g': 22,
                'carbs_g': 2,
                'fat_g': 15,
                'is_bangladeshi_food': True
            },
            # Add more foods as needed
        ]
        
        for food_data in foods:
            FoodItem.objects.get_or_create(
                name_en=food_data['name_en'],
                defaults=food_data
            )
        
        self.stdout.write(
            self.style.SUCCESS('Successfully seeded food database')
        )