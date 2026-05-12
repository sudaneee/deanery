from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from django.utils import timezone
from datetime import timedelta


@login_required
def reports_home_view(request):
    if request.user.role not in ('dean', 'deputy_dean', 'assistant_dean', 'super_admin'):
        messages.error(request, 'Access denied.')
        from django.shortcuts import redirect
        return redirect('dashboard:home')

    from accounts.models import CustomUser
    from departments.models import Department
    from memos.models import Memo
    from workflows.models import WorkflowRequest
    from tasks.models import Task
    from meetings.models import Meeting
    from communications.models import Message
    from audit.models import AuditLog

    now = timezone.now()
    last_30_days = now - timedelta(days=30)

    # Summary statistics
    stats = {
        'total_users': CustomUser.objects.filter(is_active=True).count(),
        'total_departments': Department.objects.filter(is_active=True).count(),
        'total_memos': Memo.objects.filter(created_at__gte=last_30_days).count(),
        'pending_workflows': WorkflowRequest.objects.filter(status='pending').count(),
        'approved_workflows': WorkflowRequest.objects.filter(status='approved').count(),
        'overdue_tasks': Task.objects.filter(status='overdue').count(),
        'total_meetings': Meeting.objects.filter(meeting_date__gte=last_30_days.date()).count(),
        'total_messages': Message.objects.filter(created_at__gte=last_30_days).count(),
    }

    # Department workflow stats
    dept_stats = Department.objects.annotate(
        total_workflows=Count('workflow_requests'),
        pending_count=Count('workflow_requests', filter=Q(workflow_requests__status='pending')),
        approved_count=Count('workflow_requests', filter=Q(workflow_requests__status='approved')),
    ).filter(is_active=True)

    # Workflow by type
    workflow_by_type = WorkflowRequest.objects.values('request_type').annotate(count=Count('id')).order_by('-count')
    workflow_by_status = WorkflowRequest.objects.values('status').annotate(count=Count('id'))

    # Task stats
    task_stats = Task.objects.values('status').annotate(count=Count('id'))

    # Recent activity
    recent_logs = AuditLog.objects.select_related('user').order_by('-timestamp')[:20]

    context = {
        'stats': stats,
        'dept_stats': dept_stats,
        'workflow_by_type': list(workflow_by_type),
        'workflow_by_status': list(workflow_by_status),
        'task_stats': list(task_stats),
        'recent_logs': recent_logs,
    }
    return render(request, 'reports/reports_home.html', context)
