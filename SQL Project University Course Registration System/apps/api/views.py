from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate
from django.shortcuts import get_object_or_404
from django.utils import timezone
import uuid

from apps.accounts.models import User, StudentProfile
from apps.courses.models import Course, Enrollment
from apps.payments.models import Payment
from .serializers import (
    UserSerializer, StudentProfileSerializer, CourseSerializer,
    EnrollmentSerializer, PaymentSerializer
)


# ─── Auth ──────────────────────────────────────────────────────────────────────

@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def api_login(request):
    """Obtain auth token by username/password."""
    username = request.data.get('username')
    password = request.data.get('password')
    user = authenticate(username=username, password=password)
    if user:
        token, _ = Token.objects.get_or_create(user=user)
        return Response({
            'token': token.key,
            'user_id': user.id,
            'username': user.username,
            'role': user.role,
            'full_name': user.get_full_name(),
        })
    return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['POST'])
def api_logout(request):
    """Delete auth token (logout)."""
    request.user.auth_token.delete()
    return Response({'message': 'Logged out successfully.'})


@api_view(['GET'])
def api_me(request):
    """Get current authenticated user info."""
    serializer = UserSerializer(request.user)
    data = serializer.data
    if hasattr(request.user, 'student_profile'):
        sp = StudentProfileSerializer(request.user.student_profile)
        data['student_profile'] = sp.data
    return Response(data)


# ─── Courses ──────────────────────────────────────────────────────────────────

class CourseListView(generics.ListAPIView):
    """List all active courses with optional search."""
    serializer_class = CourseSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = Course.objects.filter(status='active').select_related('instructor__user')
        q = self.request.query_params.get('q')
        dept = self.request.query_params.get('department')
        if q:
            from django.db.models import Q
            qs = qs.filter(Q(title__icontains=q) | Q(course_code__icontains=q))
        if dept:
            qs = qs.filter(department=dept)
        return qs


class CourseDetailView(generics.RetrieveAPIView):
    """Get single course details."""
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [permissions.IsAuthenticated]


# ─── Enrollments ───────────────────────────────────────────────────────────────

@api_view(['GET'])
def my_enrollments(request):
    """Get current student's enrollments."""
    student = get_object_or_404(StudentProfile, user=request.user)
    enrollments = Enrollment.objects.filter(student=student).select_related('course')
    serializer = EnrollmentSerializer(enrollments, many=True)
    return Response(serializer.data)


@api_view(['POST'])
def enroll_course(request, course_id):
    """Register for a course."""
    student = get_object_or_404(StudentProfile, user=request.user)
    course = get_object_or_404(Course, id=course_id, status='active')

    if Enrollment.objects.filter(student=student, course=course).exclude(status='dropped').exists():
        return Response({'error': 'Already enrolled in this course.'}, status=status.HTTP_400_BAD_REQUEST)

    if course.is_full:
        return Response({'error': 'Course is full.'}, status=status.HTTP_400_BAD_REQUEST)

    if not student.can_register_course(course):
        return Response({'error': 'Credit limit exceeded.'}, status=status.HTTP_400_BAD_REQUEST)

    enrollment = Enrollment.objects.create(student=student, course=course, status='pending')
    serializer = EnrollmentSerializer(enrollment)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['POST'])
def drop_course_api(request, enrollment_id):
    """Drop a registered course."""
    student = get_object_or_404(StudentProfile, user=request.user)
    enrollment = get_object_or_404(Enrollment, id=enrollment_id, student=student)

    if enrollment.status == 'dropped':
        return Response({'error': 'Already dropped.'}, status=status.HTTP_400_BAD_REQUEST)

    enrollment.status = 'dropped'
    enrollment.save()
    return Response({'message': f'Dropped {enrollment.course.course_code} successfully.'})


# ─── Payments ─────────────────────────────────────────────────────────────────

@api_view(['GET'])
def payment_list(request):
    """Get current student's payment history."""
    student = get_object_or_404(StudentProfile, user=request.user)
    payments = Payment.objects.filter(student=student)
    serializer = PaymentSerializer(payments, many=True)
    return Response(serializer.data)


@api_view(['POST'])
def make_payment_api(request):
    """Submit a payment."""
    student = get_object_or_404(StudentProfile, user=request.user)
    serializer = PaymentSerializer(data=request.data)
    if serializer.is_valid():
        payment = serializer.save(
            student=student,
            status='completed',
            semester=student.semester,
            transaction_id=request.data.get('transaction_id') or f"TXN-{uuid.uuid4().hex[:12].upper()}"
        )
        return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def payment_summary(request):
    """Get student's fee summary."""
    student = get_object_or_404(StudentProfile, user=request.user)
    approved = Enrollment.objects.filter(student=student, status='approved').select_related('course')
    total_fee = sum(e.course.total_fee for e in approved)
    total_paid = sum(p.amount for p in Payment.objects.filter(student=student, status='completed'))
    return Response({
        'total_fee': float(total_fee),
        'total_paid': float(total_paid),
        'balance_due': float(total_fee - total_paid),
        'enrolled_courses': approved.count(),
    })
