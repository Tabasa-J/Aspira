# Aspira/models.py
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

# Study Time Tracker Model
class StudySession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='study_sessions')
    subject = models.CharField(max_length=100)
    topic = models.CharField(max_length=200)
    duration_hours = models.DecimalField(max_digits=5, decimal_places=2)
    date = models.DateField(default=timezone.now)
    start_time = models.TimeField()
    end_time = models.TimeField()
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date', '-start_time']

    def __str__(self):
        return f"{self.subject} - {self.topic} ({self.duration_hours}h)"


# Expense Tracker Model
class Expense(models.Model):
    CATEGORY_CHOICES = [
        ('books', 'Books & Study Materials'),
        ('courses', 'Courses & Tutorials'),
        ('supplies', 'School Supplies'),
        ('software', 'Software & Apps'),
        ('other', 'Other'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='expenses')
    title = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    date = models.DateField(default=timezone.now)
    description = models.TextField(blank=True, null=True)
    receipt_image = models.ImageField(upload_to='receipts/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f"{self.title} - ${self.amount}"


# User Profile Extension
class UserProfile(models.Model):
    LANGUAGE_CHOICES = [
        ('en', 'English'),
        ('es', 'Spanish'),
        ('fr', 'French')
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    full_name = models.CharField(max_length=100)
    bio = models.TextField(blank=True, null=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    date_of_birth = models.DateField(null=True, blank=True)
    
    # Settings and Preferences
    email_notifications = models.BooleanField(default=True)
    dark_mode = models.BooleanField(default=True)
    study_reminders = models.BooleanField(default=True)
    weekly_reports = models.BooleanField(default=True)
    sound_effects = models.BooleanField(default=False)
    language = models.CharField(max_length=2, choices=LANGUAGE_CHOICES, default='en')
    
    # Account Export and Data
    last_data_export = models.DateTimeField(null=True, blank=True)
    account_deactivated = models.BooleanField(default=False)
    deactivation_date = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.user.username