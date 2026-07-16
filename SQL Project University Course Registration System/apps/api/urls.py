from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('auth/login/', views.api_login, name='api_login'),
    path('auth/logout/', views.api_logout, name='api_logout'),
    path('auth/me/', views.api_me, name='api_me'),

    # Courses
    path('courses/', views.CourseListView.as_view(), name='api_courses'),
    path('courses/<int:pk>/', views.CourseDetailView.as_view(), name='api_course_detail'),

    # Enrollments
    path('enrollments/', views.my_enrollments, name='api_enrollments'),
    path('enrollments/enroll/<int:course_id>/', views.enroll_course, name='api_enroll'),
    path('enrollments/drop/<int:enrollment_id>/', views.drop_course_api, name='api_drop'),

    # Payments
    path('payments/', views.payment_list, name='api_payments'),
    path('payments/pay/', views.make_payment_api, name='api_pay'),
    path('payments/summary/', views.payment_summary, name='api_payment_summary'),
]
