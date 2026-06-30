from django.core.management.base import BaseCommand
from apps.fitness.models import Workout

class Command(BaseCommand):
    help = 'Seed workout database with sample exercises'
    
    def handle(self, *args, **options):
        workouts = [
            {
                'name': 'Push-ups',
                'name_bn': 'পুশ-আপস',
                'description': 'Classic bodyweight chest exercise',
                'instructions': '1. Start in plank position\n2. Lower body until chest nearly touches floor\n3. Push back up to starting position',
                'difficulty_level': 'beginner',
                'target_muscle_group': 'Chest, Triceps, Shoulders',
                'equipment_needed': 'None',
                'duration_minutes': 10,
                'calories_per_hour': 300,
                'category': 'strength'
            },
            {
                'name': 'Running',
                'name_bn': 'দৌড়ানো',
                'description': 'Cardiovascular endurance exercise',
                'instructions': '1. Start with warm-up walk\n2. Gradually increase to running pace\n3. Maintain steady breathing',
                'difficulty_level': 'beginner',
                'target_muscle_group': 'Full Body',
                'equipment_needed': 'Running shoes',
                'duration_minutes': 30,
                'calories_per_hour': 600,
                'category': 'cardio'
            },
            # Add more workouts...
        ]
        
        for workout_data in workouts:
            Workout.objects.get_or_create(
                name=workout_data['name'],
                defaults=workout_data
            )
        
        self.stdout.write(self.style.SUCCESS('Successfully seeded workout database'))