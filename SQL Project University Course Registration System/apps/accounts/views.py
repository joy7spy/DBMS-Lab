from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import CreateView
from django.urls import reverse_lazy
from .forms import StudentRegistrationForm, CustomLoginForm, UserUpdateForm, StudentProfileUpdateForm
from .models import User


def login_view(request):
    if request.user.is_authenticated:
        return redirect_by_role(request.user)
    
    form = CustomLoginForm(request, data=request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
            return redirect_by_role(user)
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'registration/login.html', {'form': form})


def redirect_by_role(user):
    if user.role == 'student':
        return redirect('student_dashboard')
    elif user.role == 'faculty':
        return redirect('faculty_dashboard')
    elif user.role == 'admin' or user.is_superuser:
        return redirect('admin_dashboard')
    return redirect('student_dashboard')


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')


def register_view(request):
    if request.user.is_authenticated:
        return redirect_by_role(request.user)
    
    form = StudentRegistrationForm(request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful! Welcome to the system.')
            return redirect('student_dashboard')
        else:
            messages.error(request, 'Please correct the errors below.')
    return render(request, 'registration/register.html', {'form': form})


@login_required
def profile_view(request):
    user = request.user
    user_form = UserUpdateForm(request.POST or None, request.FILES or None, instance=user)
    profile_form = None

    if hasattr(user, 'student_profile'):
        profile_form = StudentProfileUpdateForm(
            request.POST or None, instance=user.student_profile
        )

    if request.method == 'POST':
        if user_form.is_valid() and (profile_form is None or profile_form.is_valid()):
            user_form.save()
            if profile_form:
                profile_form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')

    return render(request, 'registration/profile.html', {
        'user_form': user_form,
        'profile_form': profile_form,
    })
