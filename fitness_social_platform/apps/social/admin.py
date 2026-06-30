from django.contrib import admin
from .models import Post, Like, Comment, Follow

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('author', 'post_type', 'created_at', 'has_fitness_data', 'likes_count', 'comments_count')
    list_filter = ('post_type', 'created_at')
    search_fields = ('content_text', 'author__email', 'author__username')
    readonly_fields = ('created_at', 'updated_at', 'likes_count', 'comments_count')
    fieldsets = (
        ('Post Information', {
            'fields': ('author', 'post_type', 'content_text', 'image', 'fitness_data')
        }),
        ('Statistics', {
            'fields': ('likes_count', 'comments_count')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def has_fitness_data(self, obj):
        return bool(obj.fitness_data)
    has_fitness_data.boolean = True
    has_fitness_data.short_description = 'Has Fitness Data'
    
    def likes_count(self, obj):
        return obj.likes.count()
    likes_count.short_description = 'Likes'
    
    def comments_count(self, obj):
        return obj.comments.count()
    comments_count.short_description = 'Comments'

@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ('user', 'post', 'created_at')
    list_filter = ('created_at',)

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('user', 'post', 'created_at')
    list_filter = ('created_at',)

@admin.register(Follow)
class FollowAdmin(admin.ModelAdmin):
    list_display = ('follower', 'following', 'created_at')
    list_filter = ('created_at',)