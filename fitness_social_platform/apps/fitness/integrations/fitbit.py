import requests
from django.conf import settings
from django.utils import timezone
from datetime import datetime, timedelta
import base64
import logging

logger = logging.getLogger(__name__)

class FitbitIntegration:
    def __init__(self, access_token, refresh_token=None, token_expires_at=None):
        self.access_token = access_token
        self.refresh_token = refresh_token
        self.token_expires_at = token_expires_at
        self.base_url = "https://api.fitbit.com/1"
    
    def _get_auth_header(self):
        """Get Basic Auth header for token requests"""
        client_id = getattr(settings, 'FITBIT_CLIENT_ID', '')
        client_secret = getattr(settings, 'FITBIT_CLIENT_SECRET', '')
        
        if not client_id or not client_secret:
            raise ValueError("Fitbit credentials not configured")
        
        credentials = f"{client_id}:{client_secret}"
        encoded = base64.b64encode(credentials.encode()).decode()
        return f"Basic {encoded}"
    
    def _refresh_access_token(self):
        """
        Refresh the access token using the refresh token
        Fitbit uses Basic Auth with client_id:client_secret
        """
        if not self.refresh_token:
            raise ValueError("No refresh token available")
        
        token_url = 'https://api.fitbit.com/oauth2/token'
        headers = {
            'Authorization': self._get_auth_header(),
            'Content-Type': 'application/x-www-form-urlencoded'
        }
        
        data = {
            'grant_type': 'refresh_token',
            'refresh_token': self.refresh_token
        }
        
        response = requests.post(token_url, headers=headers, data=data)
        response.raise_for_status()
        token_response = response.json()
        
        self.access_token = token_response.get('access_token')
        self.refresh_token = token_response.get('refresh_token', self.refresh_token)
        expires_in = token_response.get('expires_in', 28800)  # Default 8 hours
        
        if expires_in:
            self.token_expires_at = timezone.now() + timedelta(seconds=expires_in)
        
        return self.access_token
    
    def _ensure_valid_token(self):
        """
        Check if token is expired and refresh if necessary
        Fitbit tokens typically expire in 8 hours
        """
        if self.token_expires_at and timezone.now() >= self.token_expires_at:
            self._refresh_access_token()
    
    def _make_request(self, method, endpoint, **kwargs):
        """
        Make an authenticated request to Fitbit API
        """
        self._ensure_valid_token()
        headers = kwargs.pop('headers', {})
        headers['Authorization'] = f'Bearer {self.access_token}'
        url = f'{self.base_url}/{endpoint}'
        
        # Handle params separately
        params = kwargs.pop('params', {})
        
        response = requests.request(method, url, headers=headers, params=params, **kwargs)
        
        # If token expired, try refreshing once
        if response.status_code == 401 and self.refresh_token:
            try:
                self._refresh_access_token()
                headers['Authorization'] = f'Bearer {self.access_token}'
                response = requests.request(method, url, headers=headers, params=params, **kwargs)
            except Exception as refresh_error:
                raise Exception(f"Token refresh failed: {str(refresh_error)}")
        
        # Log error details before raising
        if response.status_code != 200:
            try:
                error_data = response.json()
                error_msg = f"Fitbit API error ({response.status_code}): {error_data}"
            except:
                error_msg = f"Fitbit API error ({response.status_code}): {response.text[:200]}"
            raise Exception(error_msg)
        
        response.raise_for_status()
        return response.json()
    
    def get_user_profile(self):
        """Get user profile information"""
        return self._make_request('GET', 'user/-/profile.json')
    
    def get_activities_date(self, date):
        """
        Get activities for a specific date
        Date format: YYYY-MM-DD
        """
        return self._make_request('GET', f'user/-/activities/date/{date}.json')
    
    def get_activities_list(self, before_date=None, after_date=None, limit=20):
        """
        Get list of activities
        before_date and after_date: YYYY-MM-DD format
        Fitbit API requires exactly one of BeforeDate or AfterDate, not both
        """
        params = {}
        # Fitbit API: exactly one of BeforeDate or AfterDate must be present
        if before_date and after_date:
            # If both provided, use AfterDate (more common use case)
            logger.warning("Both before_date and after_date provided, using after_date only")
            params['afterDate'] = after_date
        elif before_date:
            params['beforeDate'] = before_date
        elif after_date:
            params['afterDate'] = after_date
        else:
            # If neither provided, use today as AfterDate to get recent activities
            params['afterDate'] = timezone.now().date().isoformat()
        
        params['limit'] = limit
        
        return self._make_request('GET', 'user/-/activities/list.json', params=params)
    
    def get_heart_rate_date(self, date):
        """Get heart rate data for a specific date"""
        return self._make_request('GET', f'user/-/activities/heart/date/{date}/1d.json')
    
    def get_sleep_date(self, date):
        """Get sleep data for a specific date"""
        return self._make_request('GET', f'user/-/sleep/date/{date}.json')
    
    def get_weight_date(self, date):
        """Get weight data for a specific date"""
        return self._make_request('GET', f'user/-/body/log/weight/date/{date}.json')
    
    def sync_activities(self, user, days_back=30):
        """
        Sync activities from Fitbit
        Returns list of activities synced
        Fitbit API requires exactly one of BeforeDate or AfterDate, not both
        """
        activities_list = []
        
        # Get activities from the last N days
        # Fitbit API: use AfterDate to get activities after a specific date
        start_date = (timezone.now().date() - timedelta(days=days_back))
        
        try:
            # Get activities list - use only AfterDate (Fitbit API requirement)
            activities_data = self.get_activities_list(
                after_date=start_date.isoformat(),
                before_date=None,  # Don't send BeforeDate
                limit=100
            )
            
            activities = activities_data.get('activities', [])
            logger.info(f"Found {len(activities)} Fitbit activities to sync")
            
            return activities
            
        except Exception as e:
            logger.error(f"Error fetching Fitbit activities: {str(e)}")
            raise
