# Aspira/admin.py
from django.contrib import admin
from .models import StudySession, UserProfile

@admin.register(StudySession)
class StudySessionAdmin(admin.ModelAdmin):
    list_display = ('user', 'subject', 'topic', 'duration_hours', 'date')
    list_filter = ('user', 'subject', 'date')
    search_fields = ('subject', 'topic', 'user__username')
    date_hierarchy = 'date'

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'full_name', 'phone_number')
    search_fields = ('user__username', 'full_name')