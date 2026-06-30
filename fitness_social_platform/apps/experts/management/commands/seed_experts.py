from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.experts.models import ExpertProfile, Article
from django.utils import timezone
from datetime import timedelta

User = get_user_model()

class Command(BaseCommand):
    help = 'Seed expert database with sample experts and articles'
    
    def handle(self, *args, **options):
        # Create or get expert users - Bangladeshi Fitness and Nutrition Experts
        experts_data = [
            # Fitness Trainers
            {
                'email': 'ahmed.hasan@fitconnect.com',
                'first_name': 'Ahmed',
                'last_name': 'Hasan',
                'username': 'trainer_ahmed',
                'expert_type': 'trainer',
                'title': 'Certified Personal Trainer & Fitness Coach',
                'bio': 'With over 10 years of experience in the fitness industry, I specialize in helping Bangladeshi clients achieve their weight loss and muscle building goals. I understand the unique challenges of maintaining fitness in our climate and lifestyle. My approach combines traditional strength training with functional movements suitable for all fitness levels.',
                'certifications': 'NASM-CPT, ACE-CPT, CSCS, ISSA Certified Trainer',
                'specializations': 'Weight Loss, Muscle Building, Body Transformation, Home Workouts, Bangladeshi Fitness',
                'experience_years': 10,
                'location': 'Gulshan, Dhaka, Bangladesh',
                'hourly_rate': 2000.00,
                'rating': 4.8,
                'total_reviews': 150,
                'is_verified': True
            },
            {
                'email': 'karim.uddin@fitconnect.com',
                'first_name': 'Karim',
                'last_name': 'Uddin',
                'username': 'trainer_karim',
                'expert_type': 'trainer',
                'title': 'Strength & Conditioning Specialist',
                'bio': 'As a strength and conditioning coach with 7 years of experience, I help athletes and fitness enthusiasts in Bangladesh reach their peak performance. I specialize in powerlifting, bodybuilding, and functional fitness training. My programs are designed considering local gym facilities and equipment availability.',
                'certifications': 'CSCS, NASM-CPT, Powerlifting Coach Certification',
                'specializations': 'Powerlifting, Bodybuilding, Strength Training, Athletic Performance, Functional Fitness',
                'experience_years': 7,
                'location': 'Dhanmondi, Dhaka, Bangladesh',
                'hourly_rate': 2200.00,
                'rating': 4.6,
                'total_reviews': 90,
                'is_verified': True
            },
            {
                'email': 'tahmina.rahman@fitconnect.com',
                'first_name': 'Tahmina',
                'last_name': 'Rahman',
                'username': 'trainer_tahmina',
                'expert_type': 'trainer',
                'title': 'Women\'s Fitness Specialist',
                'bio': 'I am a certified women\'s fitness trainer with 8 years of experience helping women in Bangladesh achieve their health and fitness goals. I specialize in postpartum fitness, weight management, and strength training for women. My programs are culturally sensitive and designed for Bangladeshi women.',
                'certifications': 'ACE-CPT, Women\'s Fitness Specialist, Pre/Post Natal Fitness',
                'specializations': 'Women\'s Fitness, Postpartum Recovery, Weight Management, Strength Training for Women',
                'experience_years': 8,
                'location': 'Banani, Dhaka, Bangladesh',
                'hourly_rate': 2100.00,
                'rating': 4.9,
                'total_reviews': 175,
                'is_verified': True
            },
            {
                'email': 'shahid.hossain@fitconnect.com',
                'first_name': 'Shahid',
                'last_name': 'Hossain',
                'username': 'trainer_shahid',
                'expert_type': 'trainer',
                'title': 'Functional Fitness & Calisthenics Coach',
                'bio': 'I specialize in bodyweight training and functional fitness, perfect for those who prefer home workouts or have limited access to gym equipment. With 6 years of experience, I help clients build strength, flexibility, and endurance using minimal equipment - ideal for the Bangladeshi lifestyle.',
                'certifications': 'ACE-CPT, Calisthenics Coach, Functional Movement Specialist',
                'specializations': 'Bodyweight Training, Calisthenics, Functional Fitness, Home Workouts, Mobility Training',
                'experience_years': 6,
                'location': 'Uttara, Dhaka, Bangladesh',
                'hourly_rate': 1800.00,
                'rating': 4.7,
                'total_reviews': 110,
                'is_verified': True
            },
            # Nutritionists/Dietitians
            {
                'email': 'fatima.khan@fitconnect.com',
                'first_name': 'Fatima',
                'last_name': 'Khan',
                'username': 'nutritionist_fatima',
                'expert_type': 'nutritionist',
                'title': 'Registered Dietitian & Nutritionist',
                'bio': 'As a registered dietitian with 8 years of experience, I specialize in creating personalized nutrition plans based on traditional Bangladeshi cuisine. I help clients manage diabetes, heart disease, and weight issues while enjoying our rich culinary heritage. My approach focuses on making healthy eating practical and sustainable for Bangladeshi families.',
                'certifications': 'RD (Registered Dietitian), MS in Clinical Nutrition, Certified Diabetes Educator',
                'specializations': 'Diabetes Management, Heart Health, Weight Management, Bangladeshi Cuisine Nutrition, Meal Planning',
                'experience_years': 8,
                'location': 'Chittagong, Bangladesh',
                'hourly_rate': 2500.00,
                'rating': 4.9,
                'total_reviews': 200,
                'is_verified': True
            },
            {
                'email': 'nusrat.jahan@fitconnect.com',
                'first_name': 'Nusrat',
                'last_name': 'Jahan',
                'username': 'nutritionist_nusrat',
                'expert_type': 'nutritionist',
                'title': 'Clinical Nutritionist & Wellness Coach',
                'bio': 'With 9 years of clinical experience, I help individuals and families in Bangladesh adopt healthier eating habits. I specialize in creating nutrition plans that incorporate local foods, seasonal vegetables, and traditional recipes made healthier. My expertise includes pediatric nutrition, women\'s health, and chronic disease management.',
                'certifications': 'MSc in Nutrition Science, Certified Wellness Coach, Pediatric Nutrition Specialist',
                'specializations': 'Clinical Nutrition, Pediatric Nutrition, Women\'s Health, Chronic Disease Management, Local Food Nutrition',
                'experience_years': 9,
                'location': 'Mirpur, Dhaka, Bangladesh',
                'hourly_rate': 2400.00,
                'rating': 4.8,
                'total_reviews': 165,
                'is_verified': True
            },
            {
                'email': 'rafiq.alam@fitconnect.com',
                'first_name': 'Rafiq',
                'last_name': 'Alam',
                'username': 'nutritionist_rafiq',
                'expert_type': 'nutritionist',
                'title': 'Sports Nutritionist & Performance Dietitian',
                'bio': 'I am a sports nutritionist with 7 years of experience working with athletes and active individuals in Bangladesh. I create performance-focused nutrition plans that support training, recovery, and competition. My expertise includes meal timing, supplementation, and optimizing nutrition for local athletes.',
                'certifications': 'CISSN (Certified Sports Nutritionist), MS in Sports Nutrition, Performance Nutrition Specialist',
                'specializations': 'Sports Nutrition, Athletic Performance, Recovery Nutrition, Meal Timing, Supplementation',
                'experience_years': 7,
                'location': 'Wari, Dhaka, Bangladesh',
                'hourly_rate': 2300.00,
                'rating': 4.7,
                'total_reviews': 95,
                'is_verified': True
            },
            {
                'email': 'sharmin.akter@fitconnect.com',
                'first_name': 'Sharmin',
                'last_name': 'Akter',
                'username': 'nutritionist_sharmin',
                'expert_type': 'nutritionist',
                'title': 'Holistic Nutritionist & Lifestyle Coach',
                'bio': 'I take a holistic approach to nutrition, focusing on the connection between food, lifestyle, and overall well-being. With 6 years of experience, I help clients in Bangladesh develop sustainable healthy eating habits. I specialize in plant-based nutrition, gut health, and creating balanced meal plans using locally available foods.',
                'certifications': 'Certified Holistic Nutritionist, Plant-Based Nutrition Certificate, Gut Health Specialist',
                'specializations': 'Holistic Nutrition, Plant-Based Diets, Gut Health, Lifestyle Coaching, Local Food Integration',
                'experience_years': 6,
                'location': 'Sylhet, Bangladesh',
                'hourly_rate': 2200.00,
                'rating': 4.6,
                'total_reviews': 85,
                'is_verified': True
            },
            # Yoga Instructor
            {
                'email': 'priya.das@fitconnect.com',
                'first_name': 'Priya',
                'last_name': 'Das',
                'username': 'yoga_priya',
                'expert_type': 'yoga_instructor',
                'title': 'Certified Yoga & Meditation Instructor',
                'bio': 'I am a certified yoga instructor with 6 years of experience teaching yoga and meditation in Bangladesh. I specialize in Hatha, Vinyasa, and restorative yoga practices. My classes are designed to help people manage stress, improve flexibility, and enhance overall well-being in our busy urban lifestyle.',
                'certifications': 'RYT-200, RYT-500, Meditation Teacher Certification, Therapeutic Yoga Specialist',
                'specializations': 'Hatha Yoga, Vinyasa Flow, Restorative Yoga, Meditation, Stress Management, Therapeutic Yoga',
                'experience_years': 6,
                'location': 'Dhanmondi, Dhaka, Bangladesh',
                'hourly_rate': 1500.00,
                'rating': 4.7,
                'total_reviews': 120,
                'is_verified': True
            },
            # Physiotherapist
            {
                'email': 'rahman.ali@fitconnect.com',
                'first_name': 'Dr. Rahman',
                'last_name': 'Ali',
                'username': 'physio_rahman',
                'expert_type': 'physiotherapist',
                'title': 'Licensed Physiotherapist & Rehabilitation Specialist',
                'bio': 'As a licensed physiotherapist with 12 years of clinical experience, I specialize in sports injury rehabilitation, chronic pain management, and post-surgery recovery. I work with patients across Bangladesh, providing evidence-based treatment and personalized rehabilitation programs.',
                'certifications': 'DPT (Doctor of Physiotherapy), OCS (Orthopedic Clinical Specialist), CSCS, Sports Medicine Certification',
                'specializations': 'Sports Injury Rehabilitation, Chronic Pain Management, Post-Surgery Recovery, Orthopedic Conditions, Manual Therapy',
                'experience_years': 12,
                'location': 'Gulshan, Dhaka, Bangladesh',
                'hourly_rate': 3000.00,
                'rating': 4.9,
                'total_reviews': 180,
                'is_verified': True
            }
        ]
        
        created_experts = []
        for expert_data in experts_data:
            user, created = User.objects.get_or_create(
                email=expert_data['email'],
                defaults={
                    'username': expert_data['username'],
                    'first_name': expert_data['first_name'],
                    'last_name': expert_data['last_name'],
                    'is_active': True
                }
            )
            
            if created:
                user.set_password('expert123')  # Default password
                user.save()
                self.stdout.write(self.style.SUCCESS(f'Created user: {user.email}'))
            
            expert_profile, created = ExpertProfile.objects.get_or_create(
                user=user,
                defaults={
                    'expert_type': expert_data['expert_type'],
                    'title': expert_data['title'],
                    'bio': expert_data['bio'],
                    'certifications': expert_data['certifications'],
                    'specializations': expert_data['specializations'],
                    'experience_years': expert_data['experience_years'],
                    'location': expert_data['location'],
                    'hourly_rate': expert_data['hourly_rate'],
                    'rating': expert_data['rating'],
                    'total_reviews': expert_data['total_reviews'],
                    'is_verified': expert_data['is_verified']
                }
            )
            
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created expert profile: {expert_profile.user.get_full_name()}'))
            else:
                self.stdout.write(self.style.WARNING(f'Expert profile already exists: {expert_profile.user.get_full_name()}'))
            
            created_experts.append(expert_profile)
        
        # Create articles for experts - Focus on Bangladeshi Fitness & Nutrition
        articles_data = [
            {
                'author': created_experts[0],  # Trainer Ahmed
                'title': 'Effective Home Workouts for Bangladeshi Fitness Enthusiasts',
                'content_body': '''Working out at home is perfect for our busy lifestyle in Bangladesh. Here are effective exercises you can do without expensive gym equipment:

1. **Bodyweight Squats**: Perfect for building leg strength. Start with 3 sets of 15-20 reps.

2. **Push-ups**: Great for upper body strength. Modify by doing knee push-ups if needed.

3. **Plank**: Hold for 30-60 seconds to strengthen your core. Essential for overall stability.

4. **Jumping Jacks**: Excellent cardio exercise that requires no equipment. Do 3 sets of 30-50 reps.

5. **Lunges**: Target your legs and glutes. Alternate legs for 3 sets of 12-15 reps per leg.

6. **Burpees**: Full-body exercise combining strength and cardio. Start with 3 sets of 10.

7. **Mountain Climbers**: Great for cardio and core. Do 3 sets of 20-30 reps.

8. **High Knees**: Simple cardio exercise. Run in place lifting knees high for 30-60 seconds.

9. **Wall Sits**: Build leg endurance. Hold for 30-60 seconds, repeat 3 times.

10. **Stair Climbing**: Use your building stairs for an excellent cardio workout.

**Tips for Success:**
- Start with 20-30 minute sessions, 3-4 times per week
- Stay hydrated, especially in our hot climate
- Combine with proper nutrition for best results
- Gradually increase intensity as you get stronger

Remember, consistency beats intensity. Start small and build up gradually!''',
                'category': 'workouts',
                'tags': 'home workouts, bodyweight exercises, fitness, Bangladeshi fitness',
                'read_time_minutes': 6,
                'is_published': True,
                'published_at': timezone.now() - timedelta(days=5)
            },
            {
                'author': created_experts[4],  # Nutritionist Fatima
                'title': 'Healthy Eating Tips for Bangladeshi Cuisine',
                'content_body': '''Bangladeshi cuisine is rich and flavorful, but it can also be high in calories. Here are some tips to enjoy traditional foods while maintaining a healthy diet:

1. **Choose Lean Proteins**: Opt for fish, chicken, and lean cuts of meat. Fish is particularly healthy and a staple in Bangladeshi cuisine.

2. **Control Rice Portions**: Rice is a staple, but portion control is important. Aim for 1 cup (cooked) per meal.

3. **Load Up on Vegetables**: Include plenty of vegetables in your meals. Bangladeshi cuisine offers many delicious vegetable dishes.

4. **Use Healthy Cooking Methods**: Steaming, grilling, and baking are healthier than deep-frying.

5. **Limit Oil**: Traditional recipes often use a lot of oil. Try reducing the amount or using healthier oils.

6. **Include Lentils**: Dal (lentils) is a great source of protein and fiber.

7. **Watch Portion Sizes**: Traditional meals can be calorie-dense, so be mindful of portions.

8. **Stay Hydrated**: Drink plenty of water throughout the day.

9. **Limit Sweets**: Traditional sweets are delicious but high in sugar. Enjoy them in moderation.

10. **Plan Your Meals**: Planning ahead helps you make healthier choices.

Remember, balance is key. You can enjoy traditional foods while maintaining a healthy lifestyle.''',
                'category': 'nutrition',
                'tags': 'nutrition, Bangladeshi cuisine, healthy eating, diet',
                'read_time_minutes': 7,
                'is_published': True,
                'published_at': timezone.now() - timedelta(days=3)
            },
            {
                'author': created_experts[5],  # Nutritionist Nusrat
                'title': 'Nutritional Benefits of Local Bangladeshi Foods',
                'content_body': '''Bangladesh is blessed with nutritious local foods. Here's how to maximize their health benefits:

**Fish (মাছ)**: Rich in omega-3 fatty acids, protein, and vitamin D. Include rui, katla, and ilish in your diet 2-3 times per week.

**Lentils (ডাল)**: Excellent source of plant-based protein and fiber. Masoor dal, moong dal, and chana dal are all nutritious options.

**Rice (ভাত)**: Choose brown rice or parboiled rice for more fiber. Control portions to 1 cup per meal.

**Local Vegetables**: 
- Spinach (পালং শাক): High in iron and vitamins
- Pumpkin (কুমড়া): Rich in beta-carotene
- Brinjal (বেগুন): Good source of fiber
- Bitter gourd (করলা): Helps with blood sugar control

**Seasonal Fruits**: 
- Mango (আম): Rich in vitamin C and antioxidants
- Guava (পেয়ারা): High in vitamin C and fiber
- Papaya (পেঁপে): Great for digestion
- Banana (কলা): Good source of potassium

**Tips for Healthy Cooking:**
- Use mustard oil or coconut oil in moderation
- Steam or grill instead of deep-frying
- Include turmeric, garlic, and ginger for their health benefits
- Limit salt and sugar in traditional recipes

Remember, our local foods are nutritious when prepared healthily!''',
                'category': 'nutrition',
                'tags': 'local foods, Bangladeshi nutrition, healthy eating, traditional foods',
                'read_time_minutes': 7,
                'is_published': True,
                'published_at': timezone.now() - timedelta(days=4)
            },
            {
                'author': created_experts[8],  # Yoga Priya
                'title': 'Yoga Poses for Stress Relief in Urban Bangladesh',
                'content_body': '''Stress is a common part of modern life, but yoga can help you manage it effectively. Here are some yoga poses that are particularly effective for stress relief:

1. **Child's Pose (Balasana)**: A calming pose that helps relieve stress and anxiety.

2. **Legs-Up-the-Wall Pose (Viparita Karani)**: Promotes relaxation and reduces stress.

3. **Corpse Pose (Savasana)**: The ultimate relaxation pose. Practice this at the end of your yoga session.

4. **Forward Fold (Uttanasana)**: Calms the mind and relieves tension in the back and neck.

5. **Seated Forward Bend (Paschimottanasana)**: Stretches the back and promotes relaxation.

6. **Cat-Cow Pose (Marjaryasana-Bitilasana)**: Helps release tension in the spine.

7. **Bridge Pose (Setu Bandhasana)**: Opens the chest and promotes relaxation.

8. **Reclining Bound Angle Pose (Supta Baddha Konasana)**: A restorative pose that calms the mind.

9. **Knee-to-Chest Pose (Apanasana)**: Relieves tension in the lower back.

10. **Corpse Pose (Savasana)**: Always end your practice with this pose for deep relaxation.

Practice these poses regularly to reduce stress and improve your overall well-being.''',
                'category': 'mental_health',
                'tags': 'yoga, stress relief, relaxation, mental health',
                'read_time_minutes': 6,
                'is_published': True,
                'published_at': timezone.now() - timedelta(days=2)
            },
            {
                'author': created_experts[9],  # Physio Rahman
                'title': 'Preventing Common Injuries in Bangladeshi Athletes',
                'content_body': '''Sports injuries can be prevented with proper preparation and technique. Here's a comprehensive guide to preventing common sports injuries:

1. **Warm-Up Properly**: Always warm up before exercise to prepare your muscles and joints.

2. **Cool Down**: Don't skip the cool-down. It helps your body recover and prevents stiffness.

3. **Stretch Regularly**: Flexibility is important for preventing injuries. Include stretching in your routine.

4. **Use Proper Equipment**: Wear appropriate gear and use equipment that's in good condition.

5. **Listen to Your Body**: If you feel pain, stop and rest. Pushing through pain can lead to injury.

6. **Gradually Increase Intensity**: Don't increase your workout intensity too quickly. Progress gradually.

7. **Stay Hydrated**: Dehydration can increase the risk of injury. Drink plenty of water.

8. **Rest and Recovery**: Give your body time to recover between intense workouts.

9. **Cross-Train**: Vary your workouts to prevent overuse injuries.

10. **Seek Professional Help**: If you're experiencing persistent pain, consult a physiotherapist.

Remember, prevention is always better than cure. Take care of your body to avoid injuries.''',
                'category': 'health_tips',
                'tags': 'sports injuries, prevention, health tips, physiotherapy',
                'read_time_minutes': 8,
                'is_published': True,
                'published_at': timezone.now() - timedelta(days=1)
            },
            {
                'author': created_experts[1],  # Trainer Karim
                'title': 'Building Muscle: A Beginner\'s Guide',
                'content_body': '''Building muscle requires a combination of proper training, nutrition, and recovery. Here's a beginner's guide to building muscle:

1. **Strength Training**: Focus on compound exercises like squats, deadlifts, and bench presses.

2. **Progressive Overload**: Gradually increase the weight or reps to continue making progress.

3. **Proper Form**: Always maintain proper form to prevent injuries and maximize results.

4. **Nutrition**: Eat enough protein (1.6-2.2g per kg of body weight) and maintain a caloric surplus.

5. **Rest and Recovery**: Muscle grows during rest, not during workouts. Get enough sleep and rest days.

6. **Consistency**: Stick to your workout routine. Consistency is key to building muscle.

7. **Track Your Progress**: Keep a workout log to track your progress and stay motivated.

8. **Stay Hydrated**: Drink plenty of water to support muscle function and recovery.

9. **Supplement Wisely**: Consider protein supplements if you're not getting enough from food.

10. **Be Patient**: Building muscle takes time. Stay consistent and patient.

Remember, building muscle is a marathon, not a sprint. Stay consistent and patient for best results.''',
                'category': 'workouts',
                'tags': 'muscle building, strength training, fitness, bodybuilding',
                'read_time_minutes': 6,
                'is_published': True,
                'published_at': timezone.now() - timedelta(days=4)
            }
        ]
        
        for article_data in articles_data:
            author = article_data.pop('author')
            article, created = Article.objects.get_or_create(
                title=article_data['title'],
                author=author,
                defaults=article_data
            )
            
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created article: {article.title}'))
            else:
                self.stdout.write(self.style.WARNING(f'Article already exists: {article.title}'))
        
        self.stdout.write(self.style.SUCCESS('Successfully seeded expert database'))

