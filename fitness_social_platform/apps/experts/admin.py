from django.contrib import admin
from .models import ExpertProfile, Article, Booking

@admin.register(ExpertProfile)
class ExpertProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'expert_type', 'is_verified', 'rating')
    list_filter = ('expert_type', 'is_verified')
    search_fields = ('user__email', 'user__first_name')

@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'category', 'is_published', 'created_at')
    list_filter = ('category', 'is_published')

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('client', 'expert', 'appointment_datetime', 'status')
    list_filter = ('status', 'payment_status')