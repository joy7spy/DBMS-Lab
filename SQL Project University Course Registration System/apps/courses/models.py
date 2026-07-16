from django.db import models
from apps.accounts.models import StudentProfile, FacultyProfile


class Course(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('cancelled', 'Cancelled'),
    ]
    course_code = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    credit_hours = models.PositiveIntegerField(default=3)
    fee_per_credit = models.DecimalField(max_digits=10, decimal_places=2, default=1000.00)
    department = models.CharField(max_length=100)
    semester = models.PositiveIntegerField(default=1)
    max_students = models.PositiveIntegerField(default=40)
    instructor = models.ForeignKey(
        FacultyProfile, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='courses'
    )
    prerequisites = models.ManyToManyField('self', blank=True, symmetrical=False)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    schedule = models.CharField(max_length=200, blank=True, help_text="e.g. Mon/Wed 10:00-11:30 AM")
    room = models.CharField(max_length=50, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.course_code} - {self.title}"

    @property
    def total_fee(self):
        return self.credit_hours * self.fee_per_credit

    @property
    def enrolled_count(self):
        return self.enrollments.filter(status='approved').count()

    @property
    def available_seats(self):
        return self.max_students - self.enrolled_count

    @property
    def is_full(self):
        return self.available_seats <= 0


class Enrollment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('dropped', 'Dropped'),
    ]
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    enrolled_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    approved_by = models.ForeignKey(
        FacultyProfile, on_delete=models.SET_NULL, null=True, blank=True
    )
    notes = models.TextField(blank=True)

    class Meta:
        unique_together = ['student', 'course']

    def __str__(self):
        return f"{self.student.student_id} - {self.course.course_code} ({self.status})"
