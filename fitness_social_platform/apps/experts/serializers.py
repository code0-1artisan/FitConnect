from rest_framework import serializers
from .models import ExpertProfile, Article, Booking
# Removed: from apps.users.serializers import UserSerializer to break import cycle

class ExpertProfileSerializer(serializers.ModelSerializer):
    # user = UserSerializer(read_only=True) # Replaced with to_representation
    
    class Meta:
        model = ExpertProfile
        fields = '__all__'
        read_only_fields = ('user', 'rating', 'total_reviews', 'created_at')

    def to_representation(self, instance):
        from apps.users.serializers import UserSerializer # Import locally
        representation = super().to_representation(instance)
        
        # Avoid serializing user field if called from UserSerializer to break loop
        if self.context.get('exclude_user_from_expert_profile'):
            representation.pop('user', None)
        else:
            representation['user'] = UserSerializer(instance.user, context=self.context).data
            
        return representation

class ArticleSerializer(serializers.ModelSerializer):
    author_details = ExpertProfileSerializer(source='author', read_only=True)
    author = serializers.PrimaryKeyRelatedField(read_only=True)
    
    class Meta:
        model = Article
        fields = '__all__'
        read_only_fields = ('views_count', 'created_at', 'updated_at', 'published_at')

class BookingSerializer(serializers.ModelSerializer):
    client_details = serializers.SerializerMethodField()
    expert_details = ExpertProfileSerializer(source='expert', read_only=True)
    
    expert_id = serializers.PrimaryKeyRelatedField(
        queryset=ExpertProfile.objects.all(), 
        source='expert', 
        write_only=True,
        required=True
    )
    appointment_datetime = serializers.DateTimeField(required=True)
    
    class Meta:
        model = Booking
        fields = [
            'id', 'client', 'client_details', 'expert_details', 'expert_id', 
            'appointment_datetime', 'duration_minutes', 'notes', 'status', 
            'payment_status', 'payment_amount', 'meeting_link', 
            'created_at', 'updated_at'
        ]
        read_only_fields = ('client', 'status', 'payment_status', 'payment_amount', 'created_at', 'updated_at', 'client_details', 'expert_details')
    
    def get_client_details(self, obj):
        from apps.users.serializers import UserSerializer # Import locally
        return UserSerializer(obj.client, context=self.context).data

    def validate_appointment_datetime(self, value):
        """Validate that appointment datetime is in the future"""
        from django.utils import timezone
        if value <= timezone.now():
            raise serializers.ValidationError("Appointment datetime must be in the future.")
        return value