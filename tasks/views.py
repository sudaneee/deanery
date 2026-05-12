from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils import timezone
from .models import Task, TaskComment
from notifications.models import Notification
from accounts.models import CustomUser
from departments.models import Department
from audit.models import AuditLog


@login_required
def task_list_view(request):
    user = request.user
    status_filter = request.GET.get('status', '')
    priority_filter = request.GET.get('priority', '')
    search = request.GET.get('search', '')

    if user.role in ('dean', 'deputy_dean', 'assistant_dean', 'super_admin'):
        tasks = Task.objects.select_related('assigned_by', 'assigned_to', 'department')
    else:
        tasks = Task.objects.filter(
            Q(assigned_to=user) | Q(assigned_by=user)
        ).select_related('assigned_by', 'assigned_to', 'department')

    if status_filter:
        tasks = tasks.filter(status=status_filter)
    if priority_filter:
        tasks = tasks.filter(priority=priority_filter)
    if search:
        tasks = tasks.filter(Q(title__icontains=search) | Q(description__icontains=search))

    tasks = tasks.order_by('-created_at')
    paginator = Paginator(tasks, 15)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'tasks/task_list.html', {
        'page_obj': page_obj,
        'status_choices': Task.STATUS_CHOICES,
        'priority_choices': Task.PRIORITY_CHOICES,
        'status_filter': status_filter,
        'priority_filter': priority_filter,
        'search': search,
    })


@login_required
def task_create_view(request):
    if request.user.role not in ('dean', 'deputy_dean', 'assistant_dean', 'super_admin', 'faculty_officer'):
        messages.error(request, 'Access denied.')
        return redirect('tasks:list')

    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        assigned_to_id = request.POST.get('assigned_to')
        priority = request.POST.get('priority', 'medium')
        deadline = request.POST.get('deadline') or None
        department_id = request.POST.get('department') or None

        if not all([title, description, assigned_to_id]):
            messages.error(request, 'Please fill in all required fields.')
        else:
            assignee = get_object_or_404(CustomUser, pk=assigned_to_id, is_active=True)
            task = Task.objects.create(
                title=title, description=description,
                assigned_by=request.user, assigned_to=assignee,
                priority=priority, deadline=deadline,
                department_id=department_id,
            )
            if 'attachment' in request.FILES:
                task.attachment = request.FILES['attachment']
                task.save(update_fields=['attachment'])

            Notification.objects.create(
                recipient=assignee,
                title=f'New Task Assigned: {task.title}',
                message=f'{request.user.get_full_name()} assigned a new task to you.',
                notification_type='task',
                link=f'/tasks/{task.pk}/',
            )
            AuditLog.log(request.user, 'create', f'Created task: {task.title}', module='tasks', obj=task, request=request)
            messages.success(request, f'Task "{task.title}" assigned successfully.')
            return redirect('tasks:detail', pk=task.pk)

    users = CustomUser.objects.filter(is_active=True).exclude(pk=request.user.pk).select_related('department')
    return render(request, 'tasks/task_form.html', {
        'users': users,
        'departments': Department.objects.filter(is_active=True),
        'priority_choices': Task.PRIORITY_CHOICES,
        'title': 'Assign New Task',
    })


@login_required
def task_detail_view(request, pk):
    task = get_object_or_404(
        Task.objects.select_related('assigned_by', 'assigned_to', 'department').prefetch_related('comments__author'),
        pk=pk
    )
    if task.is_overdue and task.status not in ('completed', 'cancelled'):
        task.status = 'overdue'
        task.save(update_fields=['status'])

    if request.method == 'POST':
        comment_text = request.POST.get('comment', '').strip()
        if comment_text:
            TaskComment.objects.create(task=task, author=request.user, content=comment_text)
            messages.success(request, 'Comment added.')
            return redirect('tasks:detail', pk=pk)

    AuditLog.log(request.user, 'view', f'Viewed task: {task.title}', module='tasks', obj=task, request=request)
    return render(request, 'tasks/task_detail.html', {'task': task})


@login_required
def task_update_status_view(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if request.user not in (task.assigned_to, task.assigned_by) and not request.user.can_approve:
        messages.error(request, 'Access denied.')
        return redirect('tasks:detail', pk=pk)

    if request.method == 'POST':
        new_status = request.POST.get('status')
        progress = request.POST.get('progress_percentage', task.progress_percentage)
        if new_status in dict(Task.STATUS_CHOICES):
            task.status = new_status
            task.progress_percentage = min(100, max(0, int(progress)))
            if new_status == 'completed':
                task.completed_at = timezone.now()
                task.progress_percentage = 100
            task.save()
            Notification.objects.create(
                recipient=task.assigned_by,
                title=f'Task Update: {task.title}',
                message=f'{request.user.get_full_name()} updated task status to {task.get_status_display()}.',
                notification_type='task',
                link=f'/tasks/{task.pk}/',
            )
            AuditLog.log(request.user, 'update', f'Updated task status: {task.title}', module='tasks', obj=task, request=request)
            messages.success(request, 'Task status updated.')
    return redirect('tasks:detail', pk=pk)
