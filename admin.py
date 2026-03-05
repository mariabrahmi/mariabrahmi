from django.contrib import admin
from .models import Employee, LoginLog

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ['matricule', 'get_full_name', 'role', 'department', 'status']
    list_filter = ['status', 'department']
    search_fields = ['matricule', 'first_name', 'last_name', 'email']
    readonly_fields = ['created_at', 'updated_at', 'last_login']


@admin.register(LoginLog)
class LoginLogAdmin(admin.ModelAdmin):
    list_display = ['employee', 'login_time', 'logout_time', 'success']
    list_filter = ['success', 'login_time']
    search_fields = ['employee__matricule']
    readonly_fields = ['login_time', 'logout_time']