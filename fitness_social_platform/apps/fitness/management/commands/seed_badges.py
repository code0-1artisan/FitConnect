from django.core.management.base import BaseCommand
from apps.gamification.models import Badge

class Command(BaseCommand):
    help = 'Seed badge database with achievement badges'
    
    def handle(self, *args, **options):
        badges = [
            {
                'name': 'First Workout',
                'name_bn': 'প্রথম ওয়ার্কআউট',
                'description': 'Completed your first workout',
                'description_bn': 'আপনার প্রথম ওয়ার্কআউট সম্পূর্ণ করেছেন',
                'badge_type': 'first_time',
                'criteria_value': 1
            },
            {
                'name': '10 Workouts',
                'name_bn': '১০টি ওয়ার্কআউট',
                'description': 'Completed 10 workouts',
                'description_bn': '১০টি ওয়ার্কআউট সম্পূর্ণ করেছেন',
                'badge_type': 'workout',
                'criteria_value': 10
            },
            # Add more badges...
        ]
        
        for badge_data in badges:
            Badge.objects.get_or_create(
                name=badge_data['name'],
                defaults=badge_data
            )
        
        self.stdout.write(self.style.SUCCESS('Successfully seeded badge database'))