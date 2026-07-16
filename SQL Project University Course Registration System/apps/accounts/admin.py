from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, StudentProfile, FacultyProfile


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Extra Info', {'fields': ('role', 'phone', 'profile_picture')}),
    )
    list_display = ['username', 'email', 'first_name', 'last_name', 'role', 'is_active']
    list_filter = ['role', 'is_active']


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ['student_id', 'user', 'department', 'semester', 'cgpa']
    search_fields = ['student_id', 'user__username', 'user__email']
    list_filter = ['department', 'semester']


@admin.register(FacultyProfile)
class FacultyProfileAdmin(admin.ModelAdmin):
    list_display = ['faculty_id', 'user', 'department', 'designation']
    search_fields = ['faculty_id', 'user__username']
