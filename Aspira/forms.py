# Aspira/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from .models import StudySession, UserProfile, Expense


class ExpenseForm(forms.ModelForm):
    """Form for creating and editing expenses"""
    class Meta:
        model = Expense
        fields = ['title', 'amount', 'category', 'date', 'description', 'receipt_image']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-input', 
                'placeholder': 'e.g., Python Programming Book'
            }),
            'amount': forms.NumberInput(attrs={
                'class': 'form-input', 
                'step': '0.01', 
                'min': '0'
            }),
            'category': forms.Select(attrs={
                'class': 'form-input'
            }),
            'date': forms.DateInput(attrs={
                'class': 'form-input', 
                'type': 'date'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-input', 
                'rows': 3, 
                'placeholder': 'Optional description...'
            }),
            'receipt_image': forms.FileInput(attrs={
                'class': 'form-input', 
                'accept': 'image/*'
            })
        }


class LoginForm(AuthenticationForm):
    """Form for user login with email or username support"""
    username = forms.CharField(
        max_length=150,
        label='Username or Email',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Username or Email'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password'
        })
    )

    def clean(self):
        username = self.cleaned_data.get('username')
        password = self.cleaned_data.get('password')

        if username and password:
            # Check if username is an email
            if '@' in username:
                try:
                    user_obj = User.objects.get(email=username)
                    username = user_obj.username
                except User.DoesNotExist:
                    raise forms.ValidationError(
                        'Invalid email or password',
                        code='invalid_login'
                    )
            
            # Now authenticate with the username
            self.user_cache = authenticate(
                self.request,
                username=username,
                password=password
            )
            
            if self.user_cache is None:
                raise forms.ValidationError(
                    'Invalid username/email or password',
                    code='invalid_login'
                )
            else:
                self.confirm_login_allowed(self.user_cache)

        return self.cleaned_data


class StudySessionForm(forms.ModelForm):
    """Form for creating and editing study sessions"""
    
    class Meta:
        model = StudySession
        fields = ['subject', 'topic', 'duration_hours', 'date', 'start_time', 'end_time', 'notes']
        widgets = {
            'subject': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Mathematics'}),
            'topic': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Calculus - Derivatives'}),
            'duration_hours': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.25', 'min': '0'}),
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Optional notes...'}),
        }


class UserProfileForm(forms.ModelForm):
    """Form for editing user profile"""
    
    class Meta:
        model = UserProfile
        fields = ['full_name', 'bio', 'phone_number', 'date_of_birth']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full name'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Tell us about yourself...'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+63 XXX XXX XXXX'}),
            'date_of_birth': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }


class UserRegistrationForm(UserCreationForm):
    """Form for user registration"""
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email address'}))
    full_name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full name'}))

    class Meta:
        model = User
        fields = ['username', 'email', 'full_name', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Password'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirm password'})

    def clean_email(self):
        """Validate that the email is unique"""
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('A user with that email already exists.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            # Create UserProfile automatically
            UserProfile.objects.create(
                user=user,
                full_name=self.cleaned_data['full_name']
            )
        return user


# Alias for backward compatibility
SignUpForm = UserRegistrationForm


class UserUpdateForm(forms.ModelForm):
    """Form for updating user account information"""
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control'}))

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last name'}),
        }


class PasswordChangeForm(forms.Form):
    """Form for changing user password"""
    old_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Current password'
        })
    )
    new_password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'New password'
        })
    )
    new_password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm new password'
        })
    )

    def clean(self):
        cleaned_data = super().clean()
        new_password1 = cleaned_data.get('new_password1')
        new_password2 = cleaned_data.get('new_password2')
        
        if new_password1 and new_password2:
            if new_password1 != new_password2:
                raise forms.ValidationError("The new passwords don't match!")
        
        # Import Django's password validation
        from django.contrib.auth import password_validation
        
        if new_password1:
            # Validate password with Django's validation rules
            password_validation.validate_password(new_password1)
            
        return cleaned_data


class UserSettingsForm(forms.ModelForm):
    """Form for user preferences and settings"""
    email_notifications = forms.BooleanField(required=False)
    dark_mode = forms.BooleanField(required=False)
    study_reminders = forms.BooleanField(required=False)
    weekly_reports = forms.BooleanField(required=False)
    sound_effects = forms.BooleanField(required=False)
    language = forms.ChoiceField(
        choices=[
            ('en', 'English'),
            ('es', 'Spanish'),
            ('fr', 'French')
        ],
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    class Meta:
        model = UserProfile
        fields = ['email_notifications', 'dark_mode', 'study_reminders', 
                 'weekly_reports', 'sound_effects', 'language']