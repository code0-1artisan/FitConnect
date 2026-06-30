from rest_framework import serializers
import json
from .models import Post, Like, Comment, Follow
from apps.users.serializers import UserSerializer
from apps.fitness.models import UserWorkoutPlan, Workout
from apps.nutrition.models import FoodItem, FoodLog

class WorkoutSerializerForPost(serializers.ModelSerializer):
    class Meta:
        model = Workout
        fields = ['name', 'category', 'difficulty_level']

class WorkoutPlanSerializerForPost(serializers.ModelSerializer):
    workout = WorkoutSerializerForPost(read_only=True)

    class Meta:
        model = UserWorkoutPlan
        fields = ['id', 'name', 'day_of_week', 'image', 'workout']

class FoodItemSerializerForPost(serializers.ModelSerializer):
    class Meta:
        model = FoodItem
        fields = ['name_en', 'name_bn', 'calories', 'protein_g', 'carbs_g', 'fat_g', 'serving_size_info']

class FoodLogSerializerForPost(serializers.ModelSerializer):
    food_item = FoodItemSerializerForPost(read_only=True)
    total_calories = serializers.SerializerMethodField()
    total_protein = serializers.SerializerMethodField()
    total_carbs = serializers.SerializerMethodField()
    total_fat = serializers.SerializerMethodField()

    class Meta:
        model = FoodLog
        fields = ['id', 'food_item', 'quantity', 'meal_type', 'notes', 'log_date', 'total_calories', 'total_protein', 'total_carbs', 'total_fat']
        read_only_fields = ['id', 'log_date']

    def get_total_calories(self, obj):
        return float(obj.total_calories)

    def get_total_protein(self, obj):
        return float(obj.total_protein)

    def get_total_carbs(self, obj):
        return float(obj.total_carbs)

    def get_total_fat(self, obj):
        return float(obj.total_fat)

class CommentSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    content = serializers.CharField(max_length=500, required=True, allow_blank=False)
    
    class Meta:
        model = Comment
        fields = ['id', 'user', 'post', 'content', 'created_at', 'updated_at']
        read_only_fields = ('id', 'user', 'post', 'created_at', 'updated_at')
    
    def validate_content(self, value):
        """Validate that content is not empty"""
        if value is None:
            raise serializers.ValidationError("Comment content is required.")
        
        # Convert to string if not already
        if not isinstance(value, str):
            value = str(value)
        
        # Strip whitespace for validation
        content_stripped = value.strip()
        if not content_stripped:
            raise serializers.ValidationError("Comment content cannot be empty.")
        
        # Check length (count characters, not bytes, for emoji support)
        if len(content_stripped) > 500:
            raise serializers.ValidationError("Comment content cannot exceed 500 characters.")
        
        # Return the stripped value (to avoid storing whitespace-only comments)
        return content_stripped

class LikeSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Like
        fields = '__all__'
        read_only_fields = ('user', 'created_at')

class PostSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    likes_count = serializers.SerializerMethodField()
    comments_count = serializers.SerializerMethodField()
    is_liked = serializers.SerializerMethodField()
    fitness_data = serializers.JSONField(required=False, allow_null=True)
    shared_workout_plan = WorkoutPlanSerializerForPost(read_only=True)
    shared_meal_log = FoodLogSerializerForPost(read_only=True)
    can_view = serializers.SerializerMethodField()
    
    class Meta:
        model = Post
        fields = '__all__'
        read_only_fields = ('author', 'created_at', 'updated_at')
    
    def validate_fitness_data(self, value):
        """Validate that fitness_data is valid JSON if provided as string"""
        if isinstance(value, str):
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                raise serializers.ValidationError("Invalid JSON format for fitness_data")
        return value
    
    def validate(self, data):
        """Validate that at least one of content_text, image, or fitness_data is provided"""
        instance = getattr(self, 'instance', None)
        
        # Process content_text if provided
        if 'content_text' in data:
            content_text = data.get('content_text', '')
            if isinstance(content_text, str):
                content_text = content_text.strip()
                data['content_text'] = content_text
        else:
            content_text = None
        
        image = data.get('image')  # None if not provided in update, None if explicitly set to None
        fitness_data = data.get('fitness_data')  # None if not provided in update
        
        if instance:
            # This is an update (PATCH or PUT)
            # Determine final values after update
            final_content = content_text if 'content_text' in data else instance.content_text
            # If image is explicitly set to None in data, it means removal; otherwise use existing or new
            if 'image' in data:
                final_image = image  # Can be None (removal), new file, or existing if not changed
            else:
                final_image = instance.image  # Keep existing
            final_fitness = fitness_data if 'fitness_data' in data else instance.fitness_data
            
            # Check if at least one field will have a value after update
            has_content = final_content and str(final_content).strip()
            has_image = final_image is not None and final_image != ''  # None or empty string means no image
            has_fitness = final_fitness is not None and final_fitness != '' and final_fitness != 'null'
            
            if not has_content and not has_image and not has_fitness:
                raise serializers.ValidationError(
                    "At least one of content_text, image, or fitness_data must be provided"
                )
        else:
            # This is a create
            content_text = data.get('content_text', '')
            if isinstance(content_text, str):
                content_text = content_text.strip()
            
            if not content_text and not image and not fitness_data:
                raise serializers.ValidationError(
                    "At least one of content_text, image, or fitness_data must be provided"
                )
        
        return data
    
    def update(self, instance, validated_data):
        # Handle fitness_data parsing if it's a string
        fitness_data = validated_data.get('fitness_data')
        if isinstance(fitness_data, str):
            try:
                parsed_data = json.loads(fitness_data)
                if parsed_data is None:
                    instance.fitness_data = None
                    validated_data.pop('fitness_data', None)
                else:
                    validated_data['fitness_data'] = parsed_data
            except json.JSONDecodeError:
                validated_data['fitness_data'] = None
        
        return super().update(instance, validated_data)
    
    def create(self, validated_data):
        # fitness_data should already be parsed by validate_fitness_data or view
        # Just ensure it's properly formatted
        fitness_data = validated_data.get('fitness_data')
        if isinstance(fitness_data, str):
            try:
                validated_data['fitness_data'] = json.loads(fitness_data)
            except json.JSONDecodeError:
                validated_data['fitness_data'] = None
        
        return super().create(validated_data)
    
    def get_likes_count(self, obj):
        return obj.likes.count()
    
    def get_comments_count(self, obj):
        # This automatically updates when comments are added/removed
        return obj.comments.count()
    
    def get_is_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.likes.filter(user=request.user).exists()
        return False
    
    def get_can_view(self, obj):
        """Check if current user can view this post based on privacy settings"""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            # Not authenticated - only public posts
            return obj.privacy_level == 'public'
        
        # Own posts are always visible
        if obj.author == request.user:
            return True
        
        # Check privacy level
        if obj.privacy_level == 'public':
            return True
        elif obj.privacy_level == 'private':
            return False
        elif obj.privacy_level == 'friends':
            # Check if current user is following the post author
            return Follow.objects.filter(follower=request.user, following=obj.author).exists()
        
        return False

class FollowSerializer(serializers.ModelSerializer):
    follower = UserSerializer(read_only=True)
    following = UserSerializer(read_only=True)
    
    class Meta:
        model = Follow
        fields = '__all__'
        read_only_fields = ('follower', 'created_at')