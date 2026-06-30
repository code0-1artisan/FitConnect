from django.conf import settings
import logging
from rest_framework.response import Response
from rest_framework import status
logger = logging.getLogger(__name__)

class ExceptionHandlingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        response = self.get_response(request)
        return response
    
    def process_exception(self, request, exception):
        logger.error(f"Exception occurred: {str(exception)}")
        
        # Return standardized error response
        return Response(
            {
                'error': 'internal_server_error',
                'message': 'An unexpected error occurred. Please try again later.',
                'detail': str(exception) if settings.DEBUG else None
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )