from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import permissions, status
from .services import GeminiAIService
from apps.fitness.models import ProgressTracker
from apps.nutrition.models import FoodLog
from django.utils import timezone
from datetime import timedelta

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def ai_chat(request):
    """Get AI expert guidance on health, fitness, and nutrition"""
    import logging
    logger = logging.getLogger(__name__)
    
    user_message = request.data.get('message', '').strip()
    conversation_history = request.data.get('conversation_history', [])
    
    logger.info(f"AI Chat request from user: {request.user.username}, message: {user_message[:50]}")
    logger.info(f"Conversation history length: {len(conversation_history)}")
    
    if not user_message:
        return Response(
            {'error': 'Message is required'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Get user context for personalized advice
    user_context = {}
    
    # Get user profile data
    if hasattr(request.user, 'profile'):
        profile = request.user.profile
        # Use current_weight_kg (the actual field name in UserProfile model)
        if profile.current_weight_kg:
            user_context['weight'] = float(profile.current_weight_kg)
        # Use fitness_goal (the actual field name in UserProfile model)
        if profile.fitness_goal:
            user_context['goals'] = profile.fitness_goal
    
    # Get recent progress data
    try:
        recent_progress = ProgressTracker.objects.filter(
            user=request.user
        ).order_by('-date')[:5]
        
        if recent_progress.exists():
            progress_summary = []
            for entry in recent_progress:
                progress_summary.append({
                    'date': entry.date.isoformat(),
                    'weight': float(entry.weight_kg) if entry.weight_kg else None
                })
            user_context['progress_data'] = progress_summary
    except Exception:
        pass
    
    # Get recent nutrition data
    try:
        today = timezone.now().date()
        recent_meals = FoodLog.objects.filter(
            user=request.user,
            log_date__gte=today - timedelta(days=7)
        )[:10]
        
        if recent_meals.exists():
            total_calories = sum(
                float(meal.total_calories) if meal.total_calories else 0 
                for meal in recent_meals
            )
            user_context['recent_calories'] = total_calories
    except Exception:
        pass
    
    # Get AI response
    try:
        service = GeminiAIService()
        
        # Check if API key is configured
        if not service.api_key:
            logger.error('Gemini API key is not configured')
            return Response(
                {'error': 'AI service is not configured. Please contact administrator.'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )
        
        logger.info(f"Calling Gemini API with message length: {len(user_message)}")
        logger.info(f"API Key present: {bool(service.api_key)}, Key length: {len(service.api_key) if service.api_key else 0}")
        logger.info(f"API URL: {service.api_url}")
        
        # Pass conversation history to the service
        ai_response = service.get_expert_advice(user_message, user_context, conversation_history)
        logger.info(f"Gemini API response received. Keys: {list(ai_response.keys())}")
        logger.info(f"Response preview: {str(ai_response)[:200]}")
        
        if 'error' in ai_response:
            logger.error(f"AI service returned error: {ai_response['error']}")
            if ai_response.get('is_off_topic'):
                return Response(
                    {
                        'message': ai_response['error'],
                        'is_off_topic': True
                    },
                    status=status.HTTP_200_OK
                )
            else:
                return Response(
                    {'error': ai_response['error']},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
        
        if 'message' not in ai_response:
            logger.error(f"AI response missing 'message' key. Response: {ai_response}")
            return Response(
                {'error': 'Invalid response from AI service. Please try again.'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        logger.info("AI response successful")
        return Response({
            'message': ai_response['message'],
            'model': ai_response.get('model', 'gemini-2.5-flash'),
            'is_off_topic': False
        })
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        logger.exception(f"Unexpected error in ai_chat: {str(e)}")
        logger.error(f"Full traceback: {error_trace}")
        return Response(
            {'error': f'An unexpected error occurred: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
