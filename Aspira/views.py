# Aspira/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Sum, Count, Avg
from django.http import JsonResponse
from django.utils import timezone
from datetime import timedelta
from .models import StudySession, UserProfile, Expense
from .forms import (
    SignUpForm, LoginForm, StudySessionForm, UserProfileForm, 
    PasswordChangeForm, UserSettingsForm, ExpenseForm
)

# Helper function to clear old messages
def clear_messages(request):
    storage = messages.get_messages(request)
    storage.used = True

# ==================== Authentication Views ====================
def landing_page(request):
    return render(request, 'landing.html')

def signup_view(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            try:
                user = form.save()
                # Don't login here, just redirect to login page with message
                messages.success(request, 'Account created successfully! Please log in.')
                return redirect('login')
            except Exception as e:
                messages.error(request, f'Error creating account: {str(e)}')
        else:
            # Add form errors to messages for visibility
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = SignUpForm()
    return render(request, 'signup.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()  # Use get_user() instead of manually authenticating
            login(request, user)
            clear_messages(request)
            return redirect('index')
        else:
            # Show form errors
            for error in form.non_field_errors():
                messages.error(request, error)
    else:
        form = LoginForm()
    
    return render(request, 'login.html', {'form': form})
    
@login_required
def logout_view(request):
    logout(request)
    clear_messages(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('landing')


# ==================== Dashboard ====================
@login_required
def index(request):
    # Calculate stats
    week_ago = timezone.now() - timedelta(days=7)
    
    study_hours = StudySession.objects.filter(
        user=request.user,
        date__gte=week_ago.date()
    ).aggregate(total=Sum('duration_hours'))['total'] or 0
    
    # Get total unique subjects studied
    subjects_count = StudySession.objects.filter(
        user=request.user
    ).values('subject').distinct().count()
    
    # Get study sessions streak (consecutive days)
    streak = 0
    current_date = timezone.now().date()
    while StudySession.objects.filter(user=request.user, date=current_date).exists():
        streak += 1
        current_date -= timedelta(days=1)
    
    context = {
        'study_hours': study_hours,
        'subjects_count': subjects_count,
        'streak': streak,
    }
    return render(request, 'index.html', context)


# ==================== Study Session CRUD ====================
@login_required
def study_session_list(request):
    sessions = StudySession.objects.filter(user=request.user).order_by('-date', '-start_time')
    
    # Calculate total hours
    total_hours = StudySession.objects.filter(user=request.user).aggregate(
        total=Sum('duration_hours')
    )['total'] or 0
    
    # Get total sessions count
    total_sessions = sessions.count()
    
    # Get unique subjects count
    unique_subjects = sessions.values('subject').distinct().count()
    
    context = {
        'sessions': sessions,
        'total_hours': round(total_hours, 1),  # Round to 1 decimal place
        'total_sessions': total_sessions,
        'unique_subjects': unique_subjects,
    }
    return render(request, 'study_sessions/list.html', context)

@login_required
def study_session_create(request):
    if request.method == 'POST':
        form = StudySessionForm(request.POST)
        if form.is_valid():
            session = form.save(commit=False)
            session.user = request.user
            session.save()
            clear_messages(request)
            messages.success(request, 'Study session added successfully!')
            return redirect('study_session_list')
    else:
        form = StudySessionForm()
    return render(request, 'study_sessions/form.html', {'form': form, 'action': 'Create'})

@login_required
def study_session_edit(request, pk):
    session = get_object_or_404(StudySession, pk=pk, user=request.user)
    if request.method == 'POST':
        form = StudySessionForm(request.POST, instance=session)
        if form.is_valid():
            form.save()
            clear_messages(request)
            messages.success(request, 'Study session updated successfully!')
            return redirect('study_session_list')
    else:
        form = StudySessionForm(instance=session)
    return render(request, 'study_sessions/form.html', {'form': form, 'action': 'Edit'})

@login_required
def study_session_delete(request, pk):
    session = get_object_or_404(StudySession, pk=pk, user=request.user)
    if request.method == 'POST':
        session.delete()
        clear_messages(request)
        messages.success(request, 'Study session deleted successfully!')
        return redirect('study_session_list')
    return render(request, 'study_sessions/delete.html', {'session': session})


# ==================== Expense Tracker Views ====================
@login_required
def expense_list(request):
    expenses = Expense.objects.filter(user=request.user).order_by('-date', '-created_at')
    
    # Calculate total amount
    total_amount = expenses.aggregate(total=Sum('amount'))['total'] or 0
    
    # Calculate average per category
    category_stats = expenses.values('category').annotate(
        total=Sum('amount'),
        count=Count('id')
    ).order_by('-total')
    
    if category_stats:
        average_per_category = sum(stat['total'] for stat in category_stats) / len(category_stats)
    else:
        average_per_category = 0
    
    context = {
        'expenses': expenses,
        'total_amount': total_amount,
        'average_per_category': round(average_per_category, 2),
        'total_entries': expenses.count(),
    }
    return render(request, 'expenses/list.html', context)

@login_required
def expense_create(request):
    if request.method == 'POST':
        form = ExpenseForm(request.POST, request.FILES)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.user = request.user
            expense.save()
            clear_messages(request)
            messages.success(request, 'Expense added successfully!')
            return redirect('expense_list')
    else:
        form = ExpenseForm()
    return render(request, 'expenses/form.html', {'form': form, 'action': 'Add'})

@login_required
def expense_edit(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    if request.method == 'POST':
        form = ExpenseForm(request.POST, request.FILES, instance=expense)
        if form.is_valid():
            form.save()
            clear_messages(request)
            messages.success(request, 'Expense updated successfully!')
            return redirect('expense_list')
    else:
        form = ExpenseForm(instance=expense)
    return render(request, 'expenses/form.html', {'form': form, 'action': 'Edit'})

@login_required
def expense_delete(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    if request.method == 'POST':
        expense.delete()
        clear_messages(request)
        messages.success(request, 'Expense deleted successfully!')
        return redirect('expense_list')
    return render(request, 'expenses/delete.html', {'expense': expense})


# ==================== Profile Views ====================
@login_required
def profile_view(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    # Calculate stats
    week_ago = timezone.now() - timedelta(days=7)
    study_hours = StudySession.objects.filter(
        user=request.user,
        date__gte=week_ago.date()
    ).aggregate(total=Sum('duration_hours'))['total'] or 0
    
    # Get total study sessions
    total_sessions = StudySession.objects.filter(user=request.user).count()
    
    # Get unique subjects studied
    subjects_studied = StudySession.objects.filter(
        user=request.user
    ).values('subject').distinct().count()
    
    context = {
        'profile': profile,
        'user': request.user,
        'study_hours': study_hours,
        'total_sessions': total_sessions,
        'subjects_studied': subjects_studied,
    }
    return render(request, 'profile.html', context)

@login_required
def profile_edit(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            clear_messages(request)
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        form = UserProfileForm(instance=profile)
    return render(request, 'profile_edit.html', {'form': form})

@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.POST)
        if form.is_valid():
            if request.user.check_password(form.cleaned_data['old_password']):
                request.user.set_password(form.cleaned_data['new_password1'])
                request.user.save()
                clear_messages(request)
                messages.success(request, 'Password changed successfully! Please log in again.')
                return redirect('login')
            else:
                messages.error(request, 'Current password is incorrect.')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{error}')
    else:
        form = PasswordChangeForm()
    return render(request, 'password_change.html', {'form': form})

@login_required
def update_settings(request):
    profile = request.user.profile
    if request.method == 'POST':
        form = UserSettingsForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            clear_messages(request)
            messages.success(request, 'Settings updated successfully!')
            
            # Apply dark mode setting
            request.session['dark_mode'] = form.cleaned_data['dark_mode']
            
            # Apply language setting
            request.session['language'] = form.cleaned_data['language']
            
            return redirect('profile')
    else:
        form = UserSettingsForm(instance=profile)
    return render(request, 'profile.html', {'settings_form': form})

@login_required
def export_user_data(request):
    user = request.user
    profile = user.profile
    
    # Collect user data
    data = {
        'user_info': {
            'username': user.username,
            'email': user.email,
            'date_joined': user.date_joined.isoformat(),
            'last_login': user.last_login.isoformat() if user.last_login else None,
        },
        'profile': {
            'full_name': profile.full_name,
            'bio': profile.bio,
            'phone_number': profile.phone_number,
            'date_of_birth': profile.date_of_birth.isoformat() if profile.date_of_birth else None,
            'email_notifications': profile.email_notifications,
            'dark_mode': profile.dark_mode,
            'study_reminders': profile.study_reminders,
            'weekly_reports': profile.weekly_reports,
            'sound_effects': profile.sound_effects,
            'language': profile.language
        },
        'study_sessions': list(StudySession.objects.filter(user=user).values())
    }
    
    # Update last export time
    profile.last_data_export = timezone.now()
    profile.save()
    
    response = JsonResponse(data, json_dumps_params={'indent': 2})
    response['Content-Disposition'] = 'attachment; filename=user_data.json'
    return response

@login_required
def deactivate_account(request):
    if request.method == 'POST':
        user = request.user
        profile = user.profile
        
        # Mark account as deactivated
        profile.account_deactivated = True
        profile.deactivation_date = timezone.now()
        profile.save()
        
        # Deactivate user account
        user.is_active = False
        user.save()
        
        logout(request)
        clear_messages(request)
        messages.info(request, 'Your account has been deactivated. We hope to see you again!')
        return redirect('landing')
    return render(request, 'profile.html')

@login_required
def delete_account(request):
    if request.method == 'POST':
        if request.POST.get('confirm_delete') == 'yes':
            user = request.user
            
            # Export user data before deletion
            export_user_data(request)
            
            # Delete the user account
            user.delete()
            
            clear_messages(request)
            messages.info(request, 'Your account has been permanently deleted. Thank you for using Aspira!')
            return redirect('landing')
    return render(request, 'profile.html')


# ==================== Admin Dashboard ====================
def is_admin(user):
    return user.is_staff or user.is_superuser

@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    total_users = User.objects.count()
    total_study_sessions = StudySession.objects.count()
    
    recent_users = User.objects.order_by('-date_joined')[:10]
    
    # Calculate average study hours per user
    avg_study_hours = StudySession.objects.values('user').annotate(
        total_hours=Sum('duration_hours')
    ).aggregate(avg_hours=Avg('total_hours'))['avg_hours'] or 0
    
    context = {
        'total_users': total_users,
        'total_study_sessions': total_study_sessions,
        'avg_study_hours': round(avg_study_hours, 2),
        'recent_users': recent_users,
    }
    return render(request, 'admin/dashboard.html', context)

@login_required
@user_passes_test(is_admin)
def admin_user_detail(request, user_id):
    user_obj = get_object_or_404(User, pk=user_id)
    study_sessions = StudySession.objects.filter(user=user_obj)
    
    # Calculate user stats
    total_hours = study_sessions.aggregate(total=Sum('duration_hours'))['total'] or 0
    total_sessions = study_sessions.count()
    subjects = study_sessions.values('subject').distinct().count()
    
    context = {
        'user_obj': user_obj,
        'study_sessions': study_sessions,
        'total_hours': total_hours,
        'total_sessions': total_sessions,
        'subjects': subjects,
    }
    return render(request, 'admin/user_detail.html', context)


# ==================== Other Views ====================
def contact(request):
    return render(request, 'contact.html')

def aboutus(request):
    return render(request, 'aboutus.html')