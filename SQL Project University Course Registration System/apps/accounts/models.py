from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_CHOICES = [
        ('student', 'Student'),
        ('faculty', 'Faculty'),
        ('admin', 'Admin'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    phone = models.CharField(max_length=20, blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)

    def is_student(self):
        return self.role == 'student'

    def is_faculty(self):
        return self.role == 'faculty'

    def is_admin_user(self):
        return self.role == 'admin'

    def __str__(self):
        return f"{self.username} ({self.role})"


class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    student_id = models.CharField(max_length=20, unique=True)
    department = models.CharField(max_length=100)
    semester = models.PositiveIntegerField(default=1)
    max_credit_limit = models.PositiveIntegerField(default=18)
    cgpa = models.DecimalField(max_digits=4, decimal_places=2, default=0.00)
    date_of_birth = models.DateField(null=True, blank=True)
    address = models.TextField(blank=True)
    enrolled_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.student_id} - {self.user.get_full_name()}"

    def get_registered_credits(self):
        from apps.courses.models import Enrollment
        enrollments = Enrollment.objects.filter(
            student=self, status='approved'
        ).select_related('course')
        return sum(e.course.credit_hours for e in enrollments)

    def can_register_course(self, course):
        current_credits = self.get_registered_credits()
        return (current_credits + course.credit_hours) <= self.max_credit_limit


class FacultyProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='faculty_profile')
    faculty_id = models.CharField(max_length=20, unique=True)
    department = models.CharField(max_length=100)
    designation = models.CharField(max_length=100)
    specialization = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f"{self.faculty_id} - {self.user.get_full_name()}"
