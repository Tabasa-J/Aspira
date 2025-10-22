from django.shortcuts import render

# Main Dashboard
def landing(request):
    return render(request, 'landing.html')

def index(request):
    return render(request, 'index.html')

# Study & Learning
def study(request):
    return render(request, 'study.html')

def readings(request):
    return render(request, 'readings.html')

# Productivity & Focus
def productivity(request):
    return render(request, 'productivity.html')

# Health & Balance
def health(request):
    return render(request, 'health.html')

def water(request):
    return render(request, 'water.html')

# Personal Management
def personal(request):
    return render(request, 'personal.html')

def profile(request):
    return render(request, 'profile.html')

# Auth & Info
def login_view(request):
    return render(request, 'login.html')

def signup_view(request):
    return render(request, 'signup.html')

def aboutus(request):
    return render(request, 'aboutus.html')

#profile
def profile(request):
    return render(request, 'profile.html')