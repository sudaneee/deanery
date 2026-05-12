from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from .models import CustomUser
from .forms import LoginForm, UserRegistrationForm, UserProfileForm, UserEditForm
from departments.models import Department
from audit.models import AuditLog


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:home')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
            return redirect(request.GET.get('next', 'dashboard:home'))
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    if request.method == 'POST':
        logout(request)
        messages.info(request, 'You have been logged out successfully.')
    return redirect('accounts:login')


@login_required
def profile_view(request):
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            AuditLog.log(request.user, 'update', 'Updated profile', module='accounts', request=request)
            messages.success(request, 'Profile updated successfully.')
            return redirect('accounts:profile')
    else:
        form = UserProfileForm(instance=request.user)
    return render(request, 'accounts/profile.html', {'form': form})


@login_required
def change_password_view(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            AuditLog.log(request.user, 'update', 'Changed password', module='accounts', request=request)
            messages.success(request, 'Password changed successfully.')
            return redirect('accounts:profile')
    else:
        form = PasswordChangeForm(request.user)
    return render(request, 'accounts/change_password.html', {'form': form})


@login_required
def user_list_view(request):
    if not (request.user.is_super_admin or request.user.role in ('dean', 'deputy_dean', 'assistant_dean')):
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')

    search = request.GET.get('search', '')
    role_filter = request.GET.get('role', '')
    dept_filter = request.GET.get('department', '')

    users = CustomUser.objects.select_related('department').order_by('first_name')
    if search:
        users = users.filter(Q(username__icontains=search) | Q(first_name__icontains=search) | Q(last_name__icontains=search) | Q(email__icontains=search))
    if role_filter:
        users = users.filter(role=role_filter)
    if dept_filter:
        users = users.filter(department_id=dept_filter)

    paginator = Paginator(users, 20)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'page_obj': page_obj,
        'departments': Department.objects.all(),
        'role_choices': CustomUser.ROLE_CHOICES,
        'search': search,
        'role_filter': role_filter,
        'dept_filter': dept_filter,
    }
    return render(request, 'accounts/user_list.html', context)


@login_required
def user_create_view(request):
    if not request.user.is_super_admin:
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            AuditLog.log(request.user, 'create', f'Created user {user.username}', module='accounts', obj=user, request=request)
            messages.success(request, f'User {user.get_full_name()} created successfully.')
            return redirect('accounts:user_list')
    else:
        form = UserRegistrationForm()
    return render(request, 'accounts/user_form.html', {'form': form, 'title': 'Create New User'})


@login_required
def user_edit_view(request, pk):
    if not request.user.is_super_admin:
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')

    user = get_object_or_404(CustomUser, pk=pk)
    if request.method == 'POST':
        form = UserEditForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            AuditLog.log(request.user, 'update', f'Updated user {user.username}', module='accounts', obj=user, request=request)
            messages.success(request, 'User updated successfully.')
            return redirect('accounts:user_list')
    else:
        form = UserEditForm(instance=user)
    return render(request, 'accounts/user_form.html', {'form': form, 'title': f'Edit User: {user.get_full_name()}', 'edit_user': user})


@login_required
def user_detail_view(request, pk):
    user = get_object_or_404(CustomUser, pk=pk)
    audit_logs = AuditLog.objects.filter(user=user).order_by('-timestamp')[:10]
    return render(request, 'accounts/user_detail.html', {'profile_user': user, 'audit_logs': audit_logs})


@login_required
def toggle_user_status(request, pk):
    if not request.user.is_super_admin:
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')
    user = get_object_or_404(CustomUser, pk=pk)
    user.is_active = not user.is_active
    user.save(update_fields=['is_active'])
    status = 'activated' if user.is_active else 'deactivated'
    AuditLog.log(request.user, 'update', f'User {user.username} {status}', module='accounts', obj=user, request=request)
    messages.success(request, f'User {user.get_full_name()} has been {status}.')
    return redirect('accounts:user_list')
