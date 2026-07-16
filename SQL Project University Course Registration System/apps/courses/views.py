from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q
from .models import Course, Enrollment
from apps.accounts.models import StudentProfile, FacultyProfile


def role_required(role):
    def decorator(view_func):
        @login_required
        def wrapper(request, *args, **kwargs):
            if request.user.role != role and not request.user.is_superuser:
                messages.error(request, 'Access denied.')
                return redirect('login')
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


@login_required
def student_dashboard(request):
    if request.user.role not in ['student']:
        if request.user.role == 'faculty':
            return redirect('faculty_dashboard')
        return redirect('admin_dashboard')
    
    student = get_object_or_404(StudentProfile, user=request.user)
    enrollments = Enrollment.objects.filter(student=student).select_related('course')
    approved = enrollments.filter(status='approved')
    pending = enrollments.filter(status='pending')
    
    total_credits = sum(e.course.credit_hours for e in approved)
    total_fee = sum(e.course.total_fee for e in approved)

    from apps.payments.models import Payment
    total_paid = sum(
        p.amount for p in Payment.objects.filter(student=student, status='completed')
    )

    context = {
        'student': student,
        'enrollments': enrollments,
        'approved_enrollments': approved,
        'pending_enrollments': pending,
        'total_credits': total_credits,
        'total_fee': total_fee,
        'total_paid': total_paid,
        'balance_due': total_fee - total_paid,
    }
    return render(request, 'student/dashboard.html', context)


@login_required
def available_courses(request):
    student = get_object_or_404(StudentProfile, user=request.user)
    query = request.GET.get('q', '')
    department = request.GET.get('dept', '')
    
    courses = Course.objects.filter(status='active').select_related('instructor__user')
    
    if query:
        courses = courses.filter(
            Q(title__icontains=query) | Q(course_code__icontains=query)
        )
    if department:
        courses = courses.filter(department=department)
    
    # Get enrolled course ids for this student
    enrolled_ids = Enrollment.objects.filter(
        student=student
    ).exclude(status='dropped').values_list('course_id', flat=True)
    
    departments = Course.objects.filter(status='active').values_list('department', flat=True).distinct()

    return render(request, 'student/available_courses.html', {
        'courses': courses,
        'enrolled_ids': list(enrolled_ids),
        'student': student,
        'query': query,
        'departments': departments,
        'selected_dept': department,
    })


@login_required
def register_course(request, course_id):
    student = get_object_or_404(StudentProfile, user=request.user)
    course = get_object_or_404(Course, id=course_id, status='active')

    if Enrollment.objects.filter(student=student, course=course).exclude(status='dropped').exists():
        messages.warning(request, f'You are already enrolled in {course.course_code}.')
        return redirect('available_courses')

    if course.is_full:
        messages.error(request, f'{course.course_code} is full. No seats available.')
        return redirect('available_courses')

    if not student.can_register_course(course):
        messages.error(request, f'Cannot register: would exceed your credit limit of {student.max_credit_limit}.')
        return redirect('available_courses')

    Enrollment.objects.create(student=student, course=course, status='pending')
    messages.success(request, f'Successfully registered for {course.course_code}. Awaiting approval.')
    return redirect('student_dashboard')


@login_required
def drop_course(request, enrollment_id):
    student = get_object_or_404(StudentProfile, user=request.user)
    enrollment = get_object_or_404(Enrollment, id=enrollment_id, student=student)

    if enrollment.status == 'dropped':
        messages.warning(request, 'Course already dropped.')
        return redirect('student_dashboard')

    enrollment.status = 'dropped'
    enrollment.save()
    messages.success(request, f'Successfully dropped {enrollment.course.course_code}.')
    return redirect('student_dashboard')


@login_required
def faculty_dashboard(request):
    if request.user.role != 'faculty' and not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('login')
    
    faculty = get_object_or_404(FacultyProfile, user=request.user)
    courses = Course.objects.filter(instructor=faculty).prefetch_related('enrollments')
    pending_approvals = Enrollment.objects.filter(
        course__instructor=faculty, status='pending'
    ).select_related('student__user', 'course')

    return render(request, 'faculty/dashboard.html', {
        'faculty': faculty,
        'courses': courses,
        'pending_approvals': pending_approvals,
    })


@login_required
def approve_enrollment(request, enrollment_id):
    if request.user.role not in ['faculty', 'admin'] and not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('login')
    
    enrollment = get_object_or_404(Enrollment, id=enrollment_id)
    action = request.POST.get('action', 'approve')
    
    if action == 'approve':
        enrollment.status = 'approved'
        enrollment.approved_at = timezone.now()
        if hasattr(request.user, 'faculty_profile'):
            enrollment.approved_by = request.user.faculty_profile
        enrollment.save()
        messages.success(request, f'Enrollment approved for {enrollment.student.user.get_full_name()}.')
    elif action == 'reject':
        enrollment.status = 'rejected'
        enrollment.notes = request.POST.get('notes', '')
        enrollment.save()
        messages.info(request, f'Enrollment rejected.')

    return redirect(request.META.get('HTTP_REFERER', 'faculty_dashboard'))


@login_required
def admin_dashboard(request):
    if request.user.role != 'admin' and not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('login')
    
    from apps.accounts.models import User
    from apps.payments.models import Payment

    total_students = StudentProfile.objects.count()
    total_courses = Course.objects.filter(status='active').count()
    total_enrollments = Enrollment.objects.filter(status='approved').count()
    total_payments = Payment.objects.filter(status='completed').count()
    recent_enrollments = Enrollment.objects.select_related('student__user', 'course').order_by('-enrolled_at')[:10]
    recent_payments = Payment.objects.select_related('student__user').order_by('-paid_at')[:10]

    return render(request, 'admin_panel/dashboard.html', {
        'total_students': total_students,
        'total_courses': total_courses,
        'total_enrollments': total_enrollments,
        'total_payments': total_payments,
        'recent_enrollments': recent_enrollments,
        'recent_payments': recent_payments,
    })


@login_required
def manage_courses(request):
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('login')
    courses = Course.objects.all().select_related('instructor__user')
    return render(request, 'admin_panel/manage_courses.html', {'courses': courses})
