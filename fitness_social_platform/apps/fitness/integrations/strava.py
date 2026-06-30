import requests
from django.conf import settings
from django.utils import timezone
from datetime import datetime, timedelta

class StravaIntegration:
    def __init__(self, access_token, refresh_token=None, token_expires_at=None):
        self.access_token = access_token
        self.refresh_token = refresh_token
        self.token_expires_at = token_expires_at
        self.base_url = "https://www.strava.com/api/v3"
    
    def _refresh_access_token(self):
        """
        Refresh the access token using the refresh token
        """
        if not self.refresh_token:
            raise ValueError("No refresh token available")
        
        client_id = getattr(settings, 'STRAVA_CLIENT_ID', '')
        client_secret = getattr(settings, 'STRAVA_CLIENT_SECRET', '')
        
        if not client_id or not client_secret:
            raise ValueError("Strava credentials not configured")
        
        token_url = 'https://www.strava.com/oauth/token'
        token_data = {
            'client_id': client_id,
            'client_secret': client_secret,
            'refresh_token': self.refresh_token,
            'grant_type': 'refresh_token'
        }
        
        response = requests.post(token_url, data=token_data)
        response.raise_for_status()
        token_response = response.json()
        
        self.access_token = token_response.get('access_token')
        self.refresh_token = token_response.get('refresh_token', self.refresh_token)
        expires_at = token_response.get('expires_at')
        
        if expires_at:
            self.token_expires_at = timezone.make_aware(
                datetime.fromtimestamp(expires_at)
            )
        
        return self.access_token
    
    def _ensure_valid_token(self):
        """
        Check if token is expired and refresh if necessary
        """
        if self.token_expires_at and timezone.now() >= self.token_expires_at:
            self._refresh_access_token()
    
    def _make_request(self, method, endpoint, **kwargs):
        """
        Make an authenticated request to Strava API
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
                error_msg = f"Strava API error ({response.status_code}): {error_data}"
            except:
                error_msg = f"Strava API error ({response.status_code}): {response.text[:200]}"
            raise Exception(error_msg)
        
        response.raise_for_status()
        return response.json()
    
    def get_athlete_info(self):
        """Get athlete profile information"""
        return self._make_request('GET', 'athlete')
    
    def get_activities(self, per_page=30, page=1, before=None, after=None):
        """
        Get athlete activities
        Args:
            per_page: Number of activities per page (max 200)
            page: Page number
            before: Unix timestamp to get activities before this time
            after: Unix timestamp to get activities after this time
        """
        params = {
            'per_page': min(per_page, 200),
            'page': page
        }
        if before:
            params['before'] = before
        if after:
            params['after'] = after
        
        return self._make_request('GET', 'athlete/activities', params=params)
    
    def get_activity(self, activity_id):
        """Get detailed information about a specific activity"""
        return self._make_request('GET', f'activities/{activity_id}')
    
    def sync_activities(self, user):
        """
        Sync activities from Strava
        Returns list of activities
        """
        activities = self.get_activities(per_page=30)
        return activities