# Aspira/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # Landing & Auth
    path('', views.landing_page, name='landing'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Dashboard
    path('index/', views.index, name='index'),
    
    # Study Sessions CRUD
    path('study-sessions/', views.study_session_list, name='study_session_list'),
    path('study-sessions/create/', views.study_session_create, name='study_session_create'),
    path('study-sessions/<int:pk>/edit/', views.study_session_edit, name='study_session_edit'),
    path('study-sessions/<int:pk>/delete/', views.study_session_delete, name='study_session_delete'),
    
    # Profile and Settings
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('profile/change-password/', views.change_password, name='change_password'),
    path('profile/settings/', views.update_settings, name='update_settings'),
    path('profile/export-data/', views.export_user_data, name='export_user_data'),
    path('profile/deactivate/', views.deactivate_account, name='deactivate_account'),
    path('profile/delete/', views.delete_account, name='delete_account'),
    
    # Expense Tracker CRUD
    path('expenses/', views.expense_list, name='expense_list'),
    path('expenses/create/', views.expense_create, name='expense_create'),
    path('expenses/<int:pk>/edit/', views.expense_edit, name='expense_edit'),
    path('expenses/<int:pk>/delete/', views.expense_delete, name='expense_delete'),
    
    # Other pages
    path('aboutus/', views.aboutus, name='aboutus'),
    path('contact/', views.contact, name='contact'),
]