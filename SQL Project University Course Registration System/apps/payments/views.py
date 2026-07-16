from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
import uuid
from .models import Payment
from .forms import PaymentForm
from apps.accounts.models import StudentProfile
from apps.courses.models import Enrollment


@login_required
def payment_dashboard(request):
    student = get_object_or_404(StudentProfile, user=request.user)
    
    approved_enrollments = Enrollment.objects.filter(
        student=student, status='approved'
    ).select_related('course')
    
    total_fee = sum(e.course.total_fee for e in approved_enrollments)
    payments = Payment.objects.filter(student=student, status='completed')
    total_paid = sum(p.amount for p in payments)
    balance_due = total_fee - total_paid

    return render(request, 'student/payment_dashboard.html', {
        'student': student,
        'approved_enrollments': approved_enrollments,
        'payments': Payment.objects.filter(student=student),
        'total_fee': total_fee,
        'total_paid': total_paid,
        'balance_due': balance_due,
    })


@login_required
def make_payment(request):
    student = get_object_or_404(StudentProfile, user=request.user)

    approved_enrollments = Enrollment.objects.filter(
        student=student, status='approved'
    ).select_related('course')
    total_fee = sum(e.course.total_fee for e in approved_enrollments)
    total_paid = sum(
        p.amount for p in Payment.objects.filter(student=student, status='completed')
    )
    balance_due = total_fee - total_paid

    form = PaymentForm(request.POST or None, initial={'amount': balance_due})

    if request.method == 'POST':
        if form.is_valid():
            payment = form.save(commit=False)
            payment.student = student
            payment.status = 'completed'  # Auto-complete for demo; in production, verify with gateway
            payment.semester = student.semester
            if not payment.transaction_id:
                payment.transaction_id = f"TXN-{uuid.uuid4().hex[:12].upper()}"
            payment.save()
            messages.success(request, f'Payment of {payment.amount} BDT completed! Receipt: {payment.receipt_number}')
            return redirect('payment_history')
        else:
            messages.error(request, 'Please correct the errors.')

    return render(request, 'student/make_payment.html', {
        'form': form,
        'student': student,
        'balance_due': balance_due,
    })


@login_required
def payment_history(request):
    student = get_object_or_404(StudentProfile, user=request.user)
    payments = Payment.objects.filter(student=student)
    return render(request, 'student/payment_history.html', {
        'student': student,
        'payments': payments,
    })


@login_required
def payment_receipt(request, payment_id):
    student = get_object_or_404(StudentProfile, user=request.user)
    payment = get_object_or_404(Payment, id=payment_id, student=student)
    return render(request, 'student/receipt.html', {
        'payment': payment,
        'student': student,
    })
