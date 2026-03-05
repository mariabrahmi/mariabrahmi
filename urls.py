from django.urls import path
from .views import (
    login_view,
    logout_view,
    profile_view,
    update_profile_view,
    list_employees_view,
    get_login_logs
)

urlpatterns = [
    # Authentification
    path('auth/login/', login_view, name='login'),
    path('auth/logout/', logout_view, name='logout'),
    
    # Profil
    path('employees/<str:matricule>/profile/', profile_view, name='profile'),
    path('employees/<str:matricule>/update/', update_profile_view, name='update_profile'),
    path('employees/<str:matricule>/login-logs/', get_login_logs, name='login_logs'),
    
    # Liste
    path('employees/list/', list_employees_view, name='list_employees'),
]