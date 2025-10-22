from django.urls import path
from . import views

urlpatterns = [
    # Main pages
    path('', views.landing, name='landing'),
    path('landing.html', views.landing, name='landing'),
    path('index.html', views.index, name='index_html'),
    
    # Study & Learning
    path('study.html', views.study, name='study'),
    
    # Productivity & Focus
    path('productivity.html', views.productivity, name='productivity'),
    
    # Health & Balance
    path('health.html', views.health, name='health'),
    
    # Personal Management
    path('personal.html', views.personal, name='personal'),
    
    
    # Auth & Info
    path('login.html', views.login_view, name='login'),
    path('signup.html', views.signup_view, name='signup'),
    path('aboutus.html', views.aboutus, name='aboutus'),

    #profile
    path('profile.html', views.profile, name='profile'),

]