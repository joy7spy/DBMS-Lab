from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.student_dashboard, name='student_dashboard'),
    path('courses/', views.available_courses, name='available_courses'),
    path('courses/register/<int:course_id>/', views.register_course, name='register_course'),
    path('courses/drop/<int:enrollment_id>/', views.drop_course, name='drop_course'),
    path('faculty/dashboard/', views.faculty_dashboard, name='faculty_dashboard'),
    path('faculty/approve/<int:enrollment_id>/', views.approve_enrollment, name='approve_enrollment'),
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/courses/', views.manage_courses, name='manage_courses'),
]
