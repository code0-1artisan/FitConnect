from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db.models import Q
from django.utils import timezone
from django.conf import settings
from django.shortcuts import redirect
from django.core.signing import Signer, BadSignature
from datetime import datetime, timedelta
from urllib.parse import urlencode
import requests
import logging
import secrets
import traceback
from .models import Workout, UserWorkoutPlan, ActivityLog, ProgressTracker, ConnectedApp
from .serializers import (
    WorkoutSerializer, WorkoutPlanSerializer, ActivityLogSerializer, 
    ProgressTrackerSerializer, ConnectedAppSerializer
)
from .integrations.strava import StravaIntegration
from .integrations.fitbit import FitbitIntegration

logger = logging.getLogger(__name__)

class WorkoutListView(generics.ListAPIView):
    serializer_class = WorkoutSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = Workout.objects.all()
        
        category = self.request.query_params.get('category')
        difficulty = self.request.query_params.get('difficulty')
        search = self.request.query_params.get('search')
        
        if category:
            queryset = queryset.filter(category=category)
        if difficulty:
            queryset = queryset.filter(difficulty_level=difficulty)
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | 
                Q(name_bn__icontains=search) |
                Q(description__icontains=search)
            )
        
        return queryset

class WorkoutPlanListCreateView(generics.ListCreateAPIView):
    serializer_class = WorkoutPlanSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return UserWorkoutPlan.objects.filter(user=self.request.user).select_related('workout')
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class WorkoutPlanDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = WorkoutPlanSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return UserWorkoutPlan.objects.filter(user=self.request.user).select_related('workout')

class ProgressTrackerListCreateView(generics.ListCreateAPIView):
    serializer_class = ProgressTrackerSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return ProgressTracker.objects.filter(user=self.request.user).order_by('-date')
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class ProgressTrackerDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ProgressTrackerSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return ProgressTracker.objects.filter(user=self.request.user)

class ActivityLogListCreateView(generics.ListCreateAPIView):
    serializer_class = ActivityLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = ActivityLog.objects.filter(user=self.request.user)
        
        activity_type = self.request.query_params.get('activity_type')
        if activity_type:
            queryset = queryset.filter(activity_type=activity_type)
        
        date_from = self.request.query_params.get('date_from')
        date_to = self.request.query_params.get('date_to')
        if date_from:
            queryset = queryset.filter(date_time__gte=date_from)
        if date_to:
            queryset = queryset.filter(date_time__lte=date_to)
        
        return queryset.order_by('-date_time')
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class ActivityLogDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ActivityLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return ActivityLog.objects.filter(user=self.request.user)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_progress_summary(request):
    days = request.query_params.get('days', 30)
    start_date = timezone.now().date() - timedelta(days=int(days))
    
    progress_data = ProgressTracker.objects.filter(
        user=request.user, 
        date__gte=start_date
    ).order_by('date')
    
    weight_data = [
        {'date': entry.date.isoformat(), 'weight_kg': float(entry.weight_kg)}
        for entry in progress_data
    ]
    
    measurements = [
        {
            'date': entry.date.isoformat(),
            'waist_cm': float(entry.waist_cm) if entry.waist_cm else None,
            'chest_cm': float(entry.chest_cm) if entry.chest_cm else None,
        }
        for entry in progress_data if entry.waist_cm or entry.chest_cm
    ]
    
    return Response({
        'weight_data': weight_data,
        'measurements': measurements
    })

# ==================== Strava Integration Views ====================

def _strava_connect_logic(request):
    """Internal function to get Strava OAuth authorization URL"""
    client_id = getattr(settings, 'STRAVA_CLIENT_ID', '')
    client_secret = getattr(settings, 'STRAVA_CLIENT_SECRET', '')
    
    logger.info(f"Strava connect request from user: {request.user.username}")
    logger.info(f"STRAVA_CLIENT_ID present: {bool(client_id)}, length: {len(client_id) if client_id else 0}")
    logger.info(f"STRAVA_CLIENT_SECRET present: {bool(client_secret)}, length: {len(client_secret) if client_secret else 0}")
    
    if not client_id or not client_secret:
        logger.error("Strava credentials not configured")
        return Response(
            {'error': 'Strava integration is not configured on the server. Please contact the administrator.'},
            status=status.HTTP_503_SERVICE_UNAVAILABLE
        )
    
    # Generate state token with signed user ID (no session needed)
    signer = Signer()
    # Create state: random_token:user_id (signed)
    random_token = secrets.token_urlsafe(32)
    state_data = f"{random_token}:{request.user.id}"
    state_token = signer.sign(state_data)
    logger.info(f"Generated signed state token for user {request.user.id}: {state_token[:30]}...")
    
    # Build callback URL
    callback_url = f"{request.scheme}://{request.get_host()}/api/v1/fitness/strava/callback/"
    
    # Build authorization URL with state parameter
    params = {
        'client_id': client_id,
        'redirect_uri': callback_url,
        'response_type': 'code',
        'scope': 'read,activity:read',
        'state': state_token
    }
    auth_url = f"https://www.strava.com/oauth/authorize?{urlencode(params)}"
    
    logger.info(f"Generated auth URL: {auth_url[:100]}...")
    return Response({'authorization_url': auth_url})

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def strava_connect(request):
    """Get Strava OAuth authorization URL (view wrapper)"""
    return _strava_connect_logic(request)

@api_view(['GET'])
@permission_classes([permissions.AllowAny])  # AllowAny because Strava redirects here
def strava_callback(request):
    """Handle Strava OAuth callback"""
    code = request.GET.get('code')
    state = request.GET.get('state')
    error = request.GET.get('error')
    
    logger.info(f"Strava callback received - code: {bool(code)}, state: {bool(state)}, error: {error}")
    logger.info(f"Request GET params: {dict(request.GET)}")
    
    frontend_url = getattr(settings, 'FRONTEND_URL', 'http://localhost:3000')
    
    if error:
        logger.error(f"Strava OAuth error: {error}")
        return redirect(f"{frontend_url}/fitness?strava_error={error}")
    
    if not code:
        logger.error("No authorization code received from Strava")
        return redirect(f"{frontend_url}/fitness?strava_error=no_code")
    
    # Get user from signed state token
    user_id = None
    if state:
        try:
            signer = Signer()
            # Unsign the state token to get the data
            state_data = signer.unsign(state)
            # Extract user ID from "random_token:user_id"
            _, user_id = state_data.split(':', 1)
            user_id = int(user_id)
            logger.info(f"Extracted user_id from state: {user_id}")
        except (BadSignature, ValueError, TypeError) as e:
            logger.error(f"Invalid state token: {str(e)}")
            logger.error(f"State token received: {state[:50]}...")
            return redirect(f"{frontend_url}/fitness?strava_error=invalid_state")
    else:
        logger.warning("No state parameter received from Strava")
        return redirect(f"{frontend_url}/fitness?strava_error=invalid_state")
    
    if not user_id:
        logger.error("Could not identify user from OAuth state")
        return redirect(f"{frontend_url}/fitness?strava_error=invalid_state")
    
    # Get user object
    from django.contrib.auth import get_user_model
    User = get_user_model()
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        logger.error(f"User with ID {user_id} not found")
        return redirect(f"{frontend_url}/fitness?strava_error=user_not_found")
    
    client_id = getattr(settings, 'STRAVA_CLIENT_ID', '')
    client_secret = getattr(settings, 'STRAVA_CLIENT_SECRET', '')
    
    if not client_id or not client_secret:
        logger.error("Strava credentials not configured")
        return redirect(f"{frontend_url}/fitness?strava_error=not_configured")
    
    # Exchange code for tokens
    callback_url = f"{request.scheme}://{request.get_host()}/api/v1/fitness/strava/callback/"
    
    token_url = 'https://www.strava.com/oauth/token'
    token_data = {
        'client_id': client_id,
        'client_secret': client_secret,
        'code': code,
        'grant_type': 'authorization_code'
    }
    
    try:
        response = requests.post(token_url, data=token_data)
        response.raise_for_status()
        token_response = response.json()
        
        access_token = token_response.get('access_token')
        refresh_token = token_response.get('refresh_token')
        expires_at = token_response.get('expires_at')
        athlete = token_response.get('athlete', {})
        athlete_id = str(athlete.get('id', ''))
        
        if not access_token or not refresh_token:
            logger.error("Missing tokens in Strava response")
            return redirect(f"{frontend_url}/fitness?strava_error=no_tokens")
        
        # Calculate expiration datetime
        expires_datetime = timezone.make_aware(datetime.fromtimestamp(expires_at)) if expires_at else timezone.now() + timedelta(hours=6)
        
        # Save or update ConnectedApp
        connected_app, created = ConnectedApp.objects.update_or_create(
            user=user,
            app_name='strava',
            defaults={
                'access_token': access_token,
                'refresh_token': refresh_token,
                'token_expires_at': expires_datetime,
                'external_user_id': athlete_id,
                'is_active': True
            }
        )
        
        logger.info(f"Strava connected for user {user.username}: created={created}")
        
        # Redirect to frontend with success
        return redirect(f"{frontend_url}/fitness?strava_connected=true")
        
    except requests.exceptions.RequestException as e:
        logger.error(f"Error exchanging Strava code for tokens: {str(e)}")
        return redirect(f"{frontend_url}/fitness?strava_error=token_exchange_failed")
    except Exception as e:
        logger.error(f"Unexpected error in Strava callback: {str(e)}")
        return redirect(f"{frontend_url}/fitness?strava_error=unexpected_error")

def _strava_sync_logic(request):
    """Internal function to sync activities from Strava"""
    import sys
    sys.stdout.flush()
    print(f"\n{'='*100}", flush=True)
    print("STRAVA_SYNC_LOGIC CALLED", flush=True)
    print(f"User: {request.user.username} (ID: {request.user.id})", flush=True)
    print(f"{'='*100}\n", flush=True)
    
    try:
        print("[1] Looking for connected Strava app...", flush=True)
        connected_app = ConnectedApp.objects.get(
            user=request.user,
            app_name='strava',
            is_active=True
        )
        print(f"[1] OK Found connected app: {connected_app.id}", flush=True)
    except ConnectedApp.DoesNotExist:
        print("[1] ERROR Strava not connected", flush=True)
        return Response(
            {'error': 'Strava is not connected. Please connect Strava first.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        # Initialize Strava integration
        print("[2] Initializing Strava integration...", flush=True)
        logger.info(f"Initializing Strava integration for user {request.user.id}")
        logger.info(f"Token expires at: {connected_app.token_expires_at}")
        logger.info(f"Current time: {timezone.now()}")
        
        try:
            strava = StravaIntegration(
                access_token=connected_app.access_token,
                refresh_token=connected_app.refresh_token,
                token_expires_at=connected_app.token_expires_at
            )
            print(f"[2] OK StravaIntegration initialized", flush=True)
        except Exception as init_error:
            print(f"[2] ERROR Initializing StravaIntegration: {str(init_error)}", flush=True)
            import traceback as tb
            print(f"[2] ERROR Traceback: {tb.format_exc()}", flush=True)
            raise
        
        # Get activities from Strava
        print("[3] Fetching activities from Strava API...", flush=True)
        logger.info("Fetching activities from Strava API...")
        try:
            activities = strava.get_activities(per_page=30)
            print(f"[3] OK Received {len(activities) if activities else 0} activities", flush=True)
            logger.info(f"Received {len(activities) if activities else 0} activities from Strava")
            
            if not activities:
                logger.warning("No activities returned from Strava API")
                return Response({
                    'message': 'No new activities to sync from Strava.',
                    'synced_count': 0,
                    'skipped_count': 0
                })
        except Exception as api_error:
            print(f"[3] ERROR Fetching activities: {str(api_error)}", flush=True)
            logger.error(f"Error fetching activities from Strava API: {str(api_error)}")
            logger.error(f"Error type: {type(api_error).__name__}")
            import traceback
            error_trace = traceback.format_exc()
            print(f"[3] ERROR Traceback: {error_trace}", flush=True)
            logger.error(f"Traceback: {error_trace}")
            return Response(
                {'error': f'Failed to fetch activities from Strava: {str(api_error)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        print("[4] Processing activities...", flush=True)
        synced_count = 0
        skipped_count = 0
        
        # Map Strava activity types to our activity types
        activity_type_map = {
            'Run': 'running',
            'Ride': 'cycling',
            'Walk': 'walking',
            'Swim': 'swimming',
            'Workout': 'workout',
            'Yoga': 'yoga',
            'WeightTraining': 'strength',
        }
        
        for activity in activities:
            try:
                # Check if activity already exists (by external_activity_id)
                external_id = str(activity.get('id', ''))
                
                if ActivityLog.objects.filter(
                    user=request.user,
                    external_activity_id=external_id,
                    source='strava'
                ).exists():
                    skipped_count += 1
                    continue
                
                # Map activity type
                strava_type = activity.get('type', '')
                activity_type = activity_type_map.get(strava_type, 'workout')
                
                # Parse date
                start_date = activity.get('start_date', '')
                if start_date:
                    try:
                        date_time = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
                        if timezone.is_naive(date_time):
                            date_time = timezone.make_aware(date_time)
                    except:
                        date_time = timezone.now()
                else:
                    date_time = timezone.now()
                
                # Get activity details
                duration_seconds = activity.get('moving_time', 0) or activity.get('elapsed_time', 0)
                distance_meters = activity.get('distance', 0)
                calories = activity.get('calories', 0)
                heart_rate_avg = activity.get('average_heartrate', 0)
                
                # Create ActivityLog
                ActivityLog.objects.create(
                    user=request.user,
                    activity_type=activity_type,
                    date_time=date_time,
                    duration_minutes=int(round(duration_seconds / 60)) if duration_seconds else 0,
                    distance_km=round(distance_meters / 1000, 2) if distance_meters else None,
                    calories_burned=calories if calories else None,
                    heart_rate_avg=int(heart_rate_avg) if heart_rate_avg else None,
                    source='strava',
                    external_activity_id=external_id,
                    notes=f"Synced from Strava: {activity.get('name', '')}"
                )
                
                synced_count += 1
                
            except Exception as e:
                logger.error(f"Error syncing individual activity: {str(e)}")
                skipped_count += 1
                continue
        
        print(f"[5] Updating sync status...", flush=True)
        # Update last_sync_at
        connected_app.last_sync_at = timezone.now()
        connected_app.save()
        
        # Update tokens if they were refreshed
        if strava.access_token != connected_app.access_token:
            print(f"[5] Updating refreshed tokens...", flush=True)
            connected_app.access_token = strava.access_token
            if strava.refresh_token:
                connected_app.refresh_token = strava.refresh_token
            if strava.token_expires_at:
                connected_app.token_expires_at = strava.token_expires_at
            connected_app.save()
        
        print(f"[5] OK Sync complete: {synced_count} synced, {skipped_count} skipped", flush=True)
        print("="*100 + "\n", flush=True)
        return Response({
            'message': f'Successfully synced {synced_count} activities from Strava.',
            'synced_count': synced_count,
            'skipped_count': skipped_count
        })
        
    except ConnectedApp.DoesNotExist:
        # This should already be caught above, but just in case
        return Response(
            {'error': 'Strava is not connected. Please connect Strava first.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        sys.stdout.flush()
        print(f"\n{'='*100}", flush=True)
        print("STRAVA_SYNC ERROR", flush=True)
        print(f"Error: {str(e)}", flush=True)
        print(f"Error Type: {type(e).__name__}", flush=True)
        print(f"\nTraceback:\n{error_trace}", flush=True)
        print("="*100 + "\n", flush=True)
        logger.error(f"Error syncing Strava activities: {str(e)}")
        logger.error(f"Error type: {type(e).__name__}")
        logger.error(f"Full traceback: {error_trace}")
        return Response(
            {'error': f'Failed to sync activities: {str(e)}', 'error_type': type(e).__name__},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def strava_sync(request):
    """Sync activities from Strava (view wrapper)"""
    return _strava_sync_logic(request)

# ==================== Fitbit Integration Views ====================

def _fitbit_connect_logic(request):
    """Internal function to get Fitbit OAuth authorization URL"""
    # Force print immediately - this will show if function is called at all
    import sys
    import os
    # Write to a file as backup debug method
    try:
        debug_file = os.path.join(settings.BASE_DIR, 'fitbit_debug.log')
        with open(debug_file, 'a', encoding='utf-8') as f:
            f.write(f"\n[{timezone.now()}] FITBIT_CONNECT CALLED\n")
            f.write(f"User: {request.user.username if hasattr(request, 'user') and request.user else 'None'}\n")
            f.flush()
    except Exception as file_err:
        print(f"DEBUG FILE ERROR: {str(file_err)}", flush=True)
    
    sys.stdout.flush()
    print("\n" + "="*100, flush=True)
    print("FITBIT CONNECT - FUNCTION CALLED", flush=True)
    print("="*100, flush=True)
    
    import traceback
    
    try:
        # Step 1: Check user
        print(f"[1] Checking user...", flush=True)
        if not hasattr(request, 'user'):
            print("ERROR: request.user does not exist", flush=True)
            return Response({'error': 'User not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)
        if not request.user:
            print("ERROR: request.user is None", flush=True)
            return Response({'error': 'User not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)
        if not hasattr(request.user, 'is_authenticated') or not request.user.is_authenticated:
            print("ERROR: User not authenticated", flush=True)
            return Response({'error': 'User not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)
        print(f"[1] OK User: {request.user.username} (ID: {request.user.id})", flush=True)
        
        # Step 2: Get credentials
        print(f"[2] Getting Fitbit credentials from settings...", flush=True)
        try:
            client_id = getattr(settings, 'FITBIT_CLIENT_ID', '')
            client_secret = getattr(settings, 'FITBIT_CLIENT_SECRET', '')
            print(f"[2] OK FITBIT_CLIENT_ID: {client_id[:5] if client_id else 'EMPTY'}... (length: {len(client_id)})", flush=True)
            print(f"[2] OK FITBIT_CLIENT_SECRET: {'***' + client_secret[-4:] if client_secret else 'EMPTY'}... (length: {len(client_secret)})", flush=True)
        except Exception as cred_error:
            print(f"[2] ERROR getting credentials: {str(cred_error)}", flush=True)
            import traceback as tb
            print(f"[2] ERROR Traceback: {tb.format_exc()}", flush=True)
            return Response({'error': f'Error reading credentials: {str(cred_error)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        # Step 3: Validate credentials
        print(f"[3] Validating credentials...", flush=True)
        if not client_id or not client_secret:
            print(f"[3] ERROR Credentials missing or empty", flush=True)
            return Response(
                {'error': 'Fitbit integration is not configured on the server. Please contact the administrator.'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )
        print(f"[3] OK Credentials validated", flush=True)
        
        # Step 4: Generate signed state token (no session needed)
        print(f"[4] Generating signed state token...", flush=True)
        try:
            signer = Signer()
            # Create state: random_token:user_id (signed)
            random_token = secrets.token_urlsafe(32)
            state_data = f"{random_token}:{request.user.id}"
            state_token = signer.sign(state_data)
            print(f"[4] OK Signed state token generated for user {request.user.id}", flush=True)
        except Exception as token_error:
            print(f"[4] ERROR generating signed token: {str(token_error)}", flush=True)
            import traceback as tb
            print(f"[4] ERROR Traceback: {tb.format_exc()}", flush=True)
            return Response({'error': f'Error generating state token: {str(token_error)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        # Step 5: Build callback URL
        print(f"[5] Building callback URL...", flush=True)
        try:
            scheme = request.scheme
            host = request.get_host()
            callback_url = f"{scheme}://{host}/api/v1/fitness/fitbit/callback/"
            print(f"[5] OK Callback URL: {callback_url}", flush=True)
        except Exception as url_error:
            print(f"[5] ERROR building callback URL: {str(url_error)}", flush=True)
            import traceback as tb
            print(f"[5] ERROR Traceback: {tb.format_exc()}", flush=True)
            return Response({'error': f'Error building callback URL: {str(url_error)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        # Step 6: Build authorization URL
        print(f"[6] Building authorization URL...", flush=True)
        try:
            params = {
                'client_id': client_id,
                'redirect_uri': callback_url,
                'response_type': 'code',
                'scope': 'activity heartrate profile sleep weight',
                'state': state_token
            }
            print(f"[6] OK Params: {list(params.keys())}", flush=True)
            auth_url = f"https://www.fitbit.com/oauth2/authorize?{urlencode(params)}"
            print(f"[6] OK Auth URL generated (length: {len(auth_url)})", flush=True)
            print(f"[6] OK Auth URL preview: {auth_url[:150]}...", flush=True)
        except Exception as url_error:
            print(f"[6] ERROR building auth URL: {str(url_error)}", flush=True)
            print(f"[6] ERROR type: {type(url_error).__name__}", flush=True)
            import traceback as tb
            print(f"[6] ERROR Traceback: {tb.format_exc()}", flush=True)
            return Response({'error': f'Error building authorization URL: {str(url_error)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        # Step 7: Return response
        print(f"[7] Returning response...", flush=True)
        try:
            response_data = {'authorization_url': auth_url}
            print(f"[7] OK Response data prepared", flush=True)
            print("="*100, flush=True)
            print("FITBIT CONNECT - SUCCESS", flush=True)
            print("="*100 + "\n", flush=True)
            sys.stdout.flush()
            return Response(response_data)
        except Exception as response_error:
            print(f"[7] ERROR creating response: {str(response_error)}", flush=True)
            import traceback as tb
            print(f"[7] ERROR Traceback: {tb.format_exc()}", flush=True)
            return Response({'error': f'Error creating response: {str(response_error)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    except Exception as e:
        error_trace = traceback.format_exc()
        
        # Write error to debug file
        try:
            debug_file = os.path.join(settings.BASE_DIR, 'fitbit_debug.log')
            with open(debug_file, 'a', encoding='utf-8') as f:
                f.write(f"\n[{timezone.now()}] FITBIT_CONNECT ERROR\n")
                f.write(f"Error Type: {type(e).__name__}\n")
                f.write(f"Error Message: {str(e)}\n")
                f.write(f"Error Args: {e.args if hasattr(e, 'args') else 'N/A'}\n")
                f.write(f"\nFull Traceback:\n{error_trace}\n")
                f.write("="*100 + "\n")
                f.flush()
        except:
            pass
        
        sys.stdout.flush()
        print("\n" + "="*100, flush=True)
        print("FITBIT CONNECT - ERROR CAUGHT", flush=True)
        print("="*100, flush=True)
        print(f"Error Type: {type(e).__name__}", flush=True)
        print(f"Error Message: {str(e)}", flush=True)
        print(f"Error Args: {e.args if hasattr(e, 'args') else 'N/A'}", flush=True)
        print("\nFull Traceback:", flush=True)
        print(error_trace, flush=True)
        print("="*100 + "\n", flush=True)
        sys.stdout.flush()
        
        # Try to log, but don't fail if logger has issues
        try:
            logger.exception(f"Error in fitbit_connect: {str(e)}")
        except:
            pass
        
        # Return detailed error response
        return Response(
            {
                'error': f'An error occurred while connecting to Fitbit: {str(e)}',
                'error_type': type(e).__name__,
                'error_details': str(e.args) if hasattr(e, 'args') else str(e)
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def fitbit_connect(request):
    """Get Fitbit OAuth authorization URL (view wrapper)"""
    return _fitbit_connect_logic(request)

@api_view(['GET'])
@permission_classes([permissions.AllowAny])  # AllowAny because Fitbit redirects here
def fitbit_callback(request):
    """Handle Fitbit OAuth callback"""
    code = request.GET.get('code')
    state = request.GET.get('state')
    error = request.GET.get('error')
    
    logger.info(f"Fitbit callback received - code: {bool(code)}, state: {bool(state)}, error: {error}")
    logger.info(f"Request GET params: {dict(request.GET)}")
    
    frontend_url = getattr(settings, 'FRONTEND_URL', 'http://localhost:3000')
    
    if error:
        logger.error(f"Fitbit OAuth error: {error}")
        return redirect(f"{frontend_url}/fitness?fitbit_error={error}")
    
    if not code:
        logger.error("No authorization code received from Fitbit")
        return redirect(f"{frontend_url}/fitness?fitbit_error=no_code")
    
    # Get user from signed state token
    user_id = None
    if state:
        try:
            signer = Signer()
            # Unsign the state token to get the data
            state_data = signer.unsign(state)
            # Extract user ID from "random_token:user_id"
            _, user_id = state_data.split(':', 1)
            user_id = int(user_id)
            logger.info(f"Extracted user_id from state: {user_id}")
        except (BadSignature, ValueError, TypeError) as e:
            logger.error(f"Invalid state token: {str(e)}")
            logger.error(f"State token received: {state[:50]}...")
            return redirect(f"{frontend_url}/fitness?fitbit_error=invalid_state")
    else:
        logger.warning("No state parameter received from Fitbit")
        return redirect(f"{frontend_url}/fitness?fitbit_error=invalid_state")
    
    if not user_id:
        logger.error("Could not identify user from OAuth state")
        return redirect(f"{frontend_url}/fitness?fitbit_error=invalid_state")
    
    # Get user object
    from django.contrib.auth import get_user_model
    User = get_user_model()
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        logger.error(f"User with ID {user_id} not found")
        return redirect(f"{frontend_url}/fitness?fitbit_error=user_not_found")
    
    client_id = getattr(settings, 'FITBIT_CLIENT_ID', '')
    client_secret = getattr(settings, 'FITBIT_CLIENT_SECRET', '')
    
    if not client_id or not client_secret:
        logger.error("Fitbit credentials not configured")
        return redirect(f"{frontend_url}/fitness?fitbit_error=not_configured")
    
    # Exchange code for tokens
    callback_url = f"{request.scheme}://{request.get_host()}/api/v1/fitness/fitbit/callback/"
    
    token_url = 'https://api.fitbit.com/oauth2/token'
    
    # Fitbit requires Basic Auth with client_id:client_secret
    import base64
    credentials = f"{client_id}:{client_secret}"
    encoded = base64.b64encode(credentials.encode()).decode()
    
    headers = {
        'Authorization': f'Basic {encoded}',
        'Content-Type': 'application/x-www-form-urlencoded'
    }
    
    token_data = {
        'client_id': client_id,
        'grant_type': 'authorization_code',
        'redirect_uri': callback_url,
        'code': code
    }
    
    try:
        response = requests.post(token_url, headers=headers, data=token_data)
        response.raise_for_status()
        token_response = response.json()
        
        access_token = token_response.get('access_token')
        refresh_token = token_response.get('refresh_token')
        expires_in = token_response.get('expires_in', 28800)  # Default 8 hours
        user_id_fitbit = token_response.get('user_id', '')
        
        if not access_token or not refresh_token:
            logger.error("Missing tokens in Fitbit response")
            return redirect(f"{frontend_url}/fitness?fitbit_error=no_tokens")
        
        # Calculate expiration datetime
        expires_datetime = timezone.now() + timedelta(seconds=expires_in)
        
        # Save or update ConnectedApp
        connected_app, created = ConnectedApp.objects.update_or_create(
            user=user,
            app_name='fitbit',
            defaults={
                'access_token': access_token,
                'refresh_token': refresh_token,
                'token_expires_at': expires_datetime,
                'external_user_id': user_id_fitbit,
                'is_active': True
            }
        )
        
        logger.info(f"Fitbit connected for user {user.username}: created={created}")
        
        # Redirect to frontend with success
        return redirect(f"{frontend_url}/fitness?fitbit_connected=true")
        
    except requests.exceptions.RequestException as e:
        logger.error(f"Error exchanging Fitbit code for tokens: {str(e)}")
        logger.error(f"Response: {e.response.text if hasattr(e, 'response') and e.response else 'No response'}")
        return redirect(f"{frontend_url}/fitness?fitbit_error=token_exchange_failed")
    except Exception as e:
        logger.error(f"Unexpected error in Fitbit callback: {str(e)}")
        return redirect(f"{frontend_url}/fitness?fitbit_error=unexpected_error")

def _fitbit_sync_logic(request):
    """Internal function to sync activities from Fitbit"""
    import sys
    import os
    import traceback
    
    # Write to debug file immediately
    try:
        debug_file = os.path.join(settings.BASE_DIR, 'fitbit_debug.log')
        with open(debug_file, 'a', encoding='utf-8') as f:
            f.write(f"\n[{timezone.now()}] FITBIT_SYNC_LOGIC CALLED\n")
            f.write(f"User: {request.user.username if hasattr(request, 'user') and request.user else 'None'}\n")
            f.flush()
    except Exception as file_err:
        pass
    
    try:
        sys.stdout.flush()
        print(f"\n{'='*100}", flush=True)
        print("FITBIT_SYNC_LOGIC CALLED", flush=True)
        print(f"User: {request.user.username} (ID: {request.user.id})", flush=True)
        print(f"{'='*100}\n", flush=True)
        
        print("[1] Looking for connected Fitbit app...", flush=True)
        connected_app = ConnectedApp.objects.get(
            user=request.user,
            app_name='fitbit',
            is_active=True
        )
        print(f"[1] OK Found connected app: {connected_app.id}", flush=True)
    except ConnectedApp.DoesNotExist:
        print("[1] ERROR Fitbit not connected", flush=True)
        return Response(
            {'error': 'Fitbit is not connected. Please connect Fitbit first.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        # Initialize Fitbit integration
        print("[2] Initializing Fitbit integration...", flush=True)
        fitbit = FitbitIntegration(
            access_token=connected_app.access_token,
            refresh_token=connected_app.refresh_token,
            token_expires_at=connected_app.token_expires_at
        )
        print(f"[2] OK FitbitIntegration initialized", flush=True)
        
        # Get activities from Fitbit (last 30 days)
        print("[3] Fetching activities from Fitbit API...", flush=True)
        try:
            activities = fitbit.sync_activities(request.user, days_back=30)
            print(f"[3] OK Received {len(activities) if activities else 0} activities", flush=True)
        except Exception as api_error:
            print(f"[3] ERROR Fetching activities: {str(api_error)}", flush=True)
            import traceback
            error_trace = traceback.format_exc()
            print(f"[3] ERROR Traceback: {error_trace}", flush=True)
            logger.error(f"Error fetching activities from Fitbit API: {str(api_error)}")
            logger.error(f"Traceback: {error_trace}")
            return Response(
                {'error': f'Failed to fetch activities from Fitbit: {str(api_error)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        print("[4] Processing activities...", flush=True)
        synced_count = 0
        skipped_count = 0
        
        # Map Fitbit activity types to our activity types
        activity_type_map = {
            'Run': 'running',
            'Bike': 'cycling',
            'Walk': 'walking',
            'Swim': 'swimming',
            'Workout': 'workout',
            'Yoga': 'yoga',
            'WeightTraining': 'strength',
            'Elliptical': 'workout',
            'Treadmill': 'running',
        }
        
        for activity in activities:
            try:
                # Check if activity already exists (by external_activity_id)
                external_id = str(activity.get('logId', ''))
                
                if ActivityLog.objects.filter(
                    user=request.user,
                    external_activity_id=external_id,
                    source='fitbit'
                ).exists():
                    skipped_count += 1
                    continue
                
                # Map activity type
                fitbit_type = activity.get('activityName', '')
                activity_type = activity_type_map.get(fitbit_type, 'workout')
                
                # Parse date
                start_time = activity.get('startTime', '')
                if start_time:
                    try:
                        # Fitbit format: "2024-01-15T10:30:00"
                        date_time = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
                        if timezone.is_naive(date_time):
                            date_time = timezone.make_aware(date_time)
                    except:
                        date_time = timezone.now()
                else:
                    date_time = timezone.now()
                
                # Get activity details
                duration_ms = activity.get('duration', 0)
                duration_minutes = int(round(duration_ms / 60000)) if duration_ms else 0
                distance_meters = activity.get('distance', 0)
                calories = activity.get('calories', 0)
                
                # Create ActivityLog
                ActivityLog.objects.create(
                    user=request.user,
                    activity_type=activity_type,
                    date_time=date_time,
                    duration_minutes=duration_minutes if duration_minutes > 0 else 1,
                    distance_km=round(distance_meters / 1000, 2) if distance_meters else None,
                    calories_burned=calories if calories else None,
                    source='fitbit',
                    external_activity_id=external_id,
                    notes=f"Synced from Fitbit: {fitbit_type}"
                )
                
                synced_count += 1
                
            except Exception as e:
                logger.error(f"Error syncing individual Fitbit activity: {str(e)}")
                skipped_count += 1
                continue
        
        # Update last_sync_at
        print(f"[5] Updating sync status...", flush=True)
        connected_app.last_sync_at = timezone.now()
        connected_app.save()
        
        # Update tokens if they were refreshed
        if fitbit.access_token != connected_app.access_token:
            print(f"[5] Updating refreshed tokens...", flush=True)
            connected_app.access_token = fitbit.access_token
            if fitbit.refresh_token:
                connected_app.refresh_token = fitbit.refresh_token
            if fitbit.token_expires_at:
                connected_app.token_expires_at = fitbit.token_expires_at
            connected_app.save()
        
        print(f"[5] OK Sync complete: {synced_count} synced, {skipped_count} skipped", flush=True)
        print("="*100 + "\n", flush=True)
        return Response({
            'message': f'Successfully synced {synced_count} activities from Fitbit.',
            'synced_count': synced_count,
            'skipped_count': skipped_count
        })
        
    except Exception as e:
        error_trace = traceback.format_exc()
        
        # Write error to debug file
        try:
            debug_file = os.path.join(settings.BASE_DIR, 'fitbit_debug.log')
            with open(debug_file, 'a', encoding='utf-8') as f:
                f.write(f"\n[{timezone.now()}] FITBIT_SYNC_LOGIC ERROR\n")
                f.write(f"Error Type: {type(e).__name__}\n")
                f.write(f"Error Message: {str(e)}\n")
                f.write(f"\nFull Traceback:\n{error_trace}\n")
                f.write("="*100 + "\n")
                f.flush()
        except:
            pass
        
        sys.stdout.flush()
        print(f"\n{'='*100}", flush=True)
        print("FITBIT_SYNC_LOGIC ERROR", flush=True)
        print(f"Error: {str(e)}", flush=True)
        print(f"Error Type: {type(e).__name__}", flush=True)
        print(f"\nTraceback:\n{error_trace}", flush=True)
        print("="*100 + "\n", flush=True)
        logger.error(f"Error syncing Fitbit activities: {str(e)}")
        logger.error(f"Error type: {type(e).__name__}")
        logger.error(f"Full traceback: {error_trace}")
        return Response(
            {'error': f'Failed to sync activities: {str(e)}', 'error_type': type(e).__name__},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def fitbit_sync(request):
    """Sync activities from Fitbit (view wrapper)"""
    return _fitbit_sync_logic(request)

# ==================== Generic App Integration Views ====================

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def app_connect(request, app_name):
    """Get OAuth authorization URL for a fitness app"""
    import sys
    import os
    # Write to debug file
    try:
        debug_file = os.path.join(settings.BASE_DIR, 'fitbit_debug.log')
        with open(debug_file, 'a', encoding='utf-8') as f:
            f.write(f"\n[{timezone.now()}] APP_CONNECT CALLED - app_name: {app_name}\n")
            f.write(f"User: {request.user.username if hasattr(request, 'user') and request.user else 'None'}\n")
            f.flush()
    except Exception as file_err:
        pass
    
    sys.stdout.flush()
    print(f"\n{'='*100}", flush=True)
    print(f"APP_CONNECT CALLED - app_name: {app_name}", flush=True)
    print(f"Request user: {request.user.username if hasattr(request, 'user') and request.user else 'None'}", flush=True)
    print(f"{'='*100}\n", flush=True)
    
    try:
        if app_name == 'strava':
            print("-> Calling strava_connect_logic...", flush=True)
            result = _strava_connect_logic(request)
            print(f"<- strava_connect_logic returned: {type(result)}", flush=True)
            return result
        elif app_name == 'fitbit':
            print("-> Calling fitbit_connect_logic...", flush=True)
            result = _fitbit_connect_logic(request)
            print(f"<- fitbit_connect_logic returned: {type(result)}", flush=True)
            return result
        else:
            print(f"[ERROR] Unknown app: {app_name}", flush=True)
            return Response(
                {'error': f'{app_name} integration is not yet available. Coming soon!'},
                status=status.HTTP_501_NOT_IMPLEMENTED
            )
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        
        # Write error to debug file
        try:
            debug_file = os.path.join(settings.BASE_DIR, 'fitbit_debug.log')
            with open(debug_file, 'a', encoding='utf-8') as f:
                f.write(f"\n[{timezone.now()}] APP_CONNECT ERROR\n")
                f.write(f"Error Type: {type(e).__name__}\n")
                f.write(f"Error Message: {str(e)}\n")
                f.write(f"\nTraceback:\n{error_trace}\n")
                f.write("="*100 + "\n")
                f.flush()
        except:
            pass
        
        print(f"\n{'='*100}", flush=True)
        print(f"ERROR IN APP_CONNECT:", flush=True)
        print(f"Error: {str(e)}", flush=True)
        print(f"Error Type: {type(e).__name__}", flush=True)
        print(f"\nTraceback:\n{error_trace}", flush=True)
        print(f"{'='*100}\n", flush=True)
        return Response(
            {'error': f'Error in app_connect: {str(e)}', 'error_type': type(e).__name__},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def app_sync(request, app_name):
    """Sync activities from a connected fitness app"""
    import sys
    import os
    import traceback
    
    # Write to debug file
    try:
        debug_file = os.path.join(settings.BASE_DIR, 'fitbit_debug.log')
        with open(debug_file, 'a', encoding='utf-8') as f:
            f.write(f"\n[{timezone.now()}] APP_SYNC CALLED - app_name: {app_name}\n")
            f.write(f"User: {request.user.username if hasattr(request, 'user') and request.user else 'None'}\n")
            f.flush()
    except Exception as file_err:
        pass
    
    sys.stdout.flush()
    print(f"\n{'='*100}", flush=True)
    print(f"APP_SYNC CALLED - app_name: {app_name}", flush=True)
    print(f"Request user: {request.user.username if hasattr(request, 'user') and request.user else 'None'}", flush=True)
    print(f"{'='*100}\n", flush=True)
    
    try:
        if app_name == 'strava':
            print("-> Calling strava_sync_logic...", flush=True)
            result = _strava_sync_logic(request)
            print(f"<- strava_sync_logic returned: {type(result)}", flush=True)
            return result
        elif app_name == 'fitbit':
            print("-> Calling fitbit_sync_logic...", flush=True)
            try:
                result = _fitbit_sync_logic(request)
                print(f"<- fitbit_sync_logic returned: {type(result)}", flush=True)
                return result
            except Exception as sync_error:
                print(f"ERROR in fitbit_sync_logic call: {str(sync_error)}", flush=True)
                import traceback as tb
                print(f"ERROR Traceback: {tb.format_exc()}", flush=True)
                raise
        else:
            print(f"[ERROR] Unknown app: {app_name}", flush=True)
            return Response(
                {'error': f'{app_name} integration is not yet available. Coming soon!'},
                status=status.HTTP_501_NOT_IMPLEMENTED
            )
    except Exception as e:
        error_trace = traceback.format_exc()
        
        # Write error to debug file
        try:
            debug_file = os.path.join(settings.BASE_DIR, 'fitbit_debug.log')
            with open(debug_file, 'a', encoding='utf-8') as f:
                f.write(f"\n[{timezone.now()}] APP_SYNC ERROR\n")
                f.write(f"Error Type: {type(e).__name__}\n")
                f.write(f"Error Message: {str(e)}\n")
                f.write(f"\nTraceback:\n{error_trace}\n")
                f.write("="*100 + "\n")
                f.flush()
        except:
            pass
        
        print(f"\n{'='*100}", flush=True)
        print(f"ERROR IN APP_SYNC:", flush=True)
        print(f"Error: {str(e)}", flush=True)
        print(f"Error Type: {type(e).__name__}", flush=True)
        print(f"\nTraceback:\n{error_trace}", flush=True)
        print(f"{'='*100}\n", flush=True)
        return Response(
            {'error': f'Error in app_sync: {str(e)}', 'error_type': type(e).__name__},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def app_disconnect(request, app_name):
    """Disconnect a fitness app"""
    try:
        connected_app = ConnectedApp.objects.get(
            user=request.user,
            app_name=app_name,
            is_active=True
        )
        connected_app.is_active = False
        connected_app.save()
        
        return Response({
            'message': f'{app_name} disconnected successfully.'
        })
    except ConnectedApp.DoesNotExist:
        return Response(
            {'error': f'{app_name} is not connected.'},
            status=status.HTTP_400_BAD_REQUEST
        )

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_connected_apps(request):
    """Get list of connected fitness apps"""
    connected_apps = ConnectedApp.objects.filter(
        user=request.user,
        is_active=True
    ).values_list('app_name', flat=True)
    
    return Response({
        'connected_apps': list(connected_apps)
    })
