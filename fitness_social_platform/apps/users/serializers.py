from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from .models import User, UserProfile

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True, required=True)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password', 'password_confirm', 'first_name', 'last_name')
        extra_kwargs = {
            'first_name': {'required': True},
            'last_name': {'required': True},
            'username': {'required': True}
        }
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(**validated_data)
        return user

class UserProfileSerializer(serializers.ModelSerializer):
    bmi = serializers.ReadOnlyField()
    bmr = serializers.ReadOnlyField()
    streak = serializers.SerializerMethodField()
    
    class Meta:
        model = UserProfile
        exclude = ('user', 'created_at', 'updated_at', 'reset_token', 
                  'reset_token_expires', 'email_verification_token', 
                  'email_verification_token_expires')
        read_only_fields = ('is_verified', 'is_completed')
    
    def get_streak(self, obj):
        return obj.calculate_streak()

class UserSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(read_only=True)
    is_verified = serializers.BooleanField(read_only=True)
    is_expert = serializers.SerializerMethodField()
    expert_profile = serializers.SerializerMethodField()
    is_following = serializers.SerializerMethodField()
    followers_count = serializers.SerializerMethodField()
    following_count = serializers.SerializerMethodField()
    role = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'profile', 'date_joined', 'last_login', 'is_verified', 'is_expert', 'expert_profile', 'is_following', 'followers_count', 'following_count', 'role')
    
    def get_is_expert(self, obj):
        """Check if user has an expert profile"""
        return hasattr(obj, 'expert_profile') and obj.expert_profile.is_verified
    
    def get_expert_profile(self, obj):
        """Get expert profile if user is an expert"""
        if hasattr(obj, 'expert_profile'):
            from apps.experts.serializers import ExpertProfileSerializer
            # Pass context to the nested serializer to avoid infinite loop
            context = self.context.copy()
            context['exclude_user_from_expert_profile'] = True
            return ExpertProfileSerializer(obj.expert_profile, context=context).data
        return None
    
    def get_is_following(self, obj):
        """Check if current user is following this user"""
        from apps.social.models import Follow
        request = self.context.get('request')
        if request and request.user.is_authenticated and request.user != obj:
            return Follow.objects.filter(follower=request.user, following=obj).exists()
        return False
    
    def get_followers_count(self, obj):
        """Get number of followers"""
        from apps.social.models import Follow
        return Follow.objects.filter(following=obj).count()
    
    def get_following_count(self, obj):
        """Get number of users this user is following"""
        from apps.social.models import Follow
        return Follow.objects.filter(follower=obj).count()
    
    def get_role(self, obj):
        """Determine user role based on permissions"""
        if obj.is_superuser or obj.is_staff:
            return 'admin'
        return 'user'

class UserLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()

class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, validators=[validate_password])
    new_password_confirm = serializers.CharField(required=True)
    
    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError({"new_password": "Password fields didn't match."})
        return attrs

class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)

class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, validators=[validate_password])
    new_password_confirm = serializers.CharField(required=True)
    
    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError({"new_password": "Password fields didn't match."})
        return attrs

class PrivacySettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ('privacy_setting', 'profile_visibility', 'fitness_stats_visibility', 'posts_visibility', 'email_notifications', 'push_notifications')

class NotificationSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ('email_notifications', 'push_notifications')