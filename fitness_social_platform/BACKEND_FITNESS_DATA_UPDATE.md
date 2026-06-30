# Backend Updates for Fitness Data in Social Feed

## Summary
Updated the backend to support fitness data in social posts and ensure comment functionality works properly.

## Changes Made

### 1. Database Model Updates
- **File**: `apps/social/models.py`
- **Changes**:
  - Added `fitness_data` JSONField to Post model
  - Made `content_text` optional (blank=True) to allow posts with only fitness data or images
  - Added `__str__` method for better admin display

### 2. Serializer Updates
- **File**: `apps/social/serializers.py`
- **Changes**:
  - Added `fitness_data` field as JSONField in PostSerializer
  - Added validation for fitness_data (handles JSON strings from FormData)
  - Added `validate()` method to ensure at least one of content_text, image, or fitness_data is provided
  - Comment count automatically updates via SerializerMethodField (no manual updates needed)

### 3. View Updates
- **File**: `apps/social/views.py`
- **Changes**:
  - Updated `PostListCreateView.create()` to handle FormData and parse fitness_data JSON string
  - Improved `FeedView` to show all posts when user has no follows (for discovery)
  - Added query optimization with select_related and prefetch_related
  - Updated `CommentListCreateView` to disable pagination (comments are typically few per post)
  - Improved like/unlike endpoints to return updated counts
  - Enhanced error handling with get_object_or_404

### 4. Admin Updates
- **File**: `apps/social/admin.py`
- **Changes**:
  - Added fitness_data display in admin
  - Added likes_count and comments_count to list display
  - Improved admin interface with fieldsets

### 5. Database Migration
- **File**: `apps/social/migrations/0002_post_fitness_data_alter_post_content_text.py`
- **Changes**:
  - Added fitness_data JSONField
  - Made content_text optional

## API Endpoints

### Create Post with Fitness Data
```
POST /api/v1/social/posts/
Content-Type: multipart/form-data

Fields:
- content_text (optional): Text content
- image (optional): Image file
- post_type: 'text', 'workout', 'meal', 'progress', 'achievement'
- fitness_data (optional): JSON string containing fitness data
  Example: {"type": "workout", "id": 1, "data": {...}}
```

### Get Feed (returns fitness_data)
```
GET /api/v1/social/feed/
Returns: List of posts with fitness_data included
```

### Get Comments
```
GET /api/v1/social/posts/{post_id}/comments/
Returns: List of comments (not paginated)
```

### Create Comment
```
POST /api/v1/social/posts/{post_id}/comments/
Body: {"content": "Comment text"}
Returns: Created comment
```

## Testing

1. **Test Post Creation with Fitness Data**:
   - Create a post with fitness_data
   - Verify fitness_data is stored correctly
   - Verify post appears in feed with fitness_data

2. **Test Comment Functionality**:
   - Add a comment to a post
   - Verify comment count updates
   - Verify comments are returned correctly

3. **Test Feed**:
   - Verify feed returns posts with fitness_data
   - Verify comment counts are accurate
   - Verify like counts are accurate

## Migration Commands

```bash
# Create migration
python manage.py makemigrations social

# Apply migration
python manage.py migrate social
```

## Notes

- Comment count updates automatically - no manual updates needed
- Fitness data is stored as JSON in the database
- FormData sends fitness_data as a string, which is parsed in the view
- Feed shows all posts if user has no follows (for content discovery)
- Comments are not paginated (typically few per post)

