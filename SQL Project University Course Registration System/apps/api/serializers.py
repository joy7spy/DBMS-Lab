from rest_framework import serializers
from apps.accounts.models import User, StudentProfile, FacultyProfile
from apps.courses.models import Course, Enrollment
from apps.payments.models import Payment


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email', 'role']
        read_only_fields = ['id']


class StudentProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    registered_credits = serializers.SerializerMethodField()

    class Meta:
        model = StudentProfile
        fields = ['id', 'student_id', 'department', 'semester', 'cgpa',
                  'max_credit_limit', 'registered_credits', 'user']

    def get_registered_credits(self, obj):
        return obj.get_registered_credits()


class FacultyProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = FacultyProfile
        fields = ['id', 'faculty_id', 'department', 'designation', 'user']


class CourseSerializer(serializers.ModelSerializer):
    instructor_name = serializers.SerializerMethodField()
    enrolled_count = serializers.ReadOnlyField()
    available_seats = serializers.ReadOnlyField()
    total_fee = serializers.ReadOnlyField()

    class Meta:
        model = Course
        fields = ['id', 'course_code', 'title', 'description', 'credit_hours',
                  'fee_per_credit', 'total_fee', 'department', 'semester',
                  'max_students', 'enrolled_count', 'available_seats',
                  'instructor_name', 'status', 'schedule', 'room']

    def get_instructor_name(self, obj):
        if obj.instructor:
            return obj.instructor.user.get_full_name()
        return None


class EnrollmentSerializer(serializers.ModelSerializer):
    course = CourseSerializer(read_only=True)
    course_id = serializers.PrimaryKeyRelatedField(
        queryset=Course.objects.all(), source='course', write_only=True
    )

    class Meta:
        model = Enrollment
        fields = ['id', 'course', 'course_id', 'status', 'enrolled_at', 'approved_at']
        read_only_fields = ['status', 'enrolled_at', 'approved_at']


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ['id', 'amount', 'method', 'status', 'transaction_id',
                  'description', 'paid_at', 'receipt_number', 'semester']
        read_only_fields = ['status', 'paid_at', 'receipt_number']
