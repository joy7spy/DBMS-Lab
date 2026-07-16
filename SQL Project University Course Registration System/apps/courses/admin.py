from django.contrib import admin
from .models import Course, Enrollment


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['course_code', 'title', 'department', 'credit_hours', 'fee_per_credit', 'status', 'enrolled_count']
    list_filter = ['department', 'status', 'semester']
    search_fields = ['course_code', 'title']
    filter_horizontal = ['prerequisites']

    def enrolled_count(self, obj):
        return obj.enrolled_count
    enrolled_count.short_description = 'Enrolled'


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'status', 'enrolled_at', 'approved_at']
    list_filter = ['status', 'course__department']
    search_fields = ['student__student_id', 'course__course_code']
    actions = ['approve_selected', 'reject_selected']

    def approve_selected(self, request, queryset):
        from django.utils import timezone
        queryset.filter(status='pending').update(status='approved', approved_at=timezone.now())
        self.message_user(request, "Selected enrollments approved.")
    approve_selected.short_description = "Approve selected enrollments"

    def reject_selected(self, request, queryset):
        queryset.filter(status='pending').update(status='rejected')
        self.message_user(request, "Selected enrollments rejected.")
    reject_selected.short_description = "Reject selected enrollments"
