from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.utils import timezone
from datetime import timedelta


@login_required
def dashboard_home(request):
    user = request.user
    now = timezone.now()

    from memos.models import Memo
    from workflows.models import WorkflowRequest, WorkflowStep
    from tasks.models import Task
    from meetings.models import Meeting
    from communications.models import Thread
    from notifications.models import Notification
    from accounts.models import CustomUser
    from departments.models import Department

    context = {'user': user}

    if user.role in ('dean', 'super_admin'):
        pending_approvals = WorkflowStep.objects.filter(
            approver=user, status='pending'
        ).select_related('workflow').count()
        recent_memos = Memo.objects.filter(status='sent').select_related('created_by').order_by('-sent_at')[:5]
        upcoming_meetings = Meeting.objects.filter(
            meeting_date__gte=now.date(), status='scheduled'
        ).order_by('meeting_date', 'start_time')[:5]
        pending_workflows = WorkflowRequest.objects.filter(status='pending').order_by('-created_at')[:5]
        total_depts = Department.objects.filter(is_active=True).count()
        total_users = CustomUser.objects.filter(is_active=True).count()
        overdue_tasks = Task.objects.filter(status='overdue').count()

        # Charts data
        workflow_stats = WorkflowRequest.objects.values('status').annotate(count=Count('id'))
        dept_activity = Department.objects.annotate(
            workflow_count=Count('workflow_requests')
        ).filter(is_active=True).order_by('-workflow_count')[:8]

        context.update({
            'pending_approvals': pending_approvals,
            'recent_memos': recent_memos,
            'upcoming_meetings': upcoming_meetings,
            'pending_workflows': pending_workflows,
            'total_depts': total_depts,
            'total_users': total_users,
            'overdue_tasks': overdue_tasks,
            'workflow_stats': list(workflow_stats),
            'dept_activity': list(dept_activity.values('name', 'workflow_count')),
            'template': 'dashboard/dean_dashboard.html',
        })
        return render(request, 'dashboard/dean_dashboard.html', context)

    elif user.role == 'deputy_dean':
        pending_steps = WorkflowStep.objects.filter(
            approver=user, status='pending'
        ).select_related('workflow__submitted_by').order_by('-workflow__created_at')
        recent_memos = Memo.objects.filter(status='sent').order_by('-sent_at')[:5]
        upcoming_meetings = Meeting.objects.filter(
            meeting_date__gte=now.date(), status='scheduled'
        ).order_by('meeting_date')[:5]
        pending_workflows = WorkflowRequest.objects.filter(status='under_review').count()
        approved_this_month = WorkflowRequest.objects.filter(
            status='approved', updated_at__month=now.month
        ).count()

        context.update({
            'pending_steps': pending_steps,
            'recent_memos': recent_memos,
            'upcoming_meetings': upcoming_meetings,
            'pending_workflows': pending_workflows,
            'approved_this_month': approved_this_month,
        })
        return render(request, 'dashboard/deputy_dean_dashboard.html', context)

    elif user.role == 'assistant_dean':
        pending_steps = WorkflowStep.objects.filter(
            approver=user, status='pending'
        ).select_related('workflow__submitted_by', 'workflow__department').order_by('-workflow__created_at')[:10]
        recent_memos = Memo.objects.filter(status='sent').order_by('-sent_at')[:5]
        upcoming_meetings = Meeting.objects.filter(
            meeting_date__gte=now.date(), status='scheduled'
        ).order_by('meeting_date')[:5]
        dept_submissions = WorkflowRequest.objects.values('department__name').annotate(
            count=Count('id')
        ).order_by('-count')[:5]
        total_pending = WorkflowStep.objects.filter(approver=user, status='pending').count()
        tasks_assigned = Task.objects.filter(assigned_by=user, status='in_progress').count()

        context.update({
            'pending_steps': pending_steps,
            'recent_memos': recent_memos,
            'upcoming_meetings': upcoming_meetings,
            'dept_submissions': list(dept_submissions),
            'total_pending': total_pending,
            'tasks_assigned': tasks_assigned,
        })
        return render(request, 'dashboard/assistant_dean_dashboard.html', context)

    elif user.role == 'hod':
        dept = user.department
        received_memos = Memo.objects.filter(
            Q(recipient_users=user) | Q(recipient_departments=dept),
            status='sent'
        ).distinct().order_by('-sent_at')[:5]

        pending_tasks = Task.objects.filter(
            assigned_to=user, status__in=['pending', 'in_progress']
        ).order_by('deadline')[:5]

        my_workflows = WorkflowRequest.objects.filter(
            submitted_by=user
        ).order_by('-created_at')[:5]

        upcoming_meetings = Meeting.objects.filter(
            attendees=user, meeting_date__gte=now.date(), status='scheduled'
        ).order_by('meeting_date')[:5]

        unread_memos = Memo.objects.filter(
            Q(recipient_users=user) | Q(recipient_departments=dept),
            status='sent'
        ).exclude(acknowledgements__user=user).distinct().count()

        context.update({
            'dept': dept,
            'received_memos': received_memos,
            'pending_tasks': pending_tasks,
            'my_workflows': my_workflows,
            'upcoming_meetings': upcoming_meetings,
            'unread_memos': unread_memos,
        })
        return render(request, 'dashboard/hod_dashboard.html', context)

    else:
        # Faculty officer and admin staff
        recent_tasks = Task.objects.filter(
            Q(assigned_to=user) | Q(assigned_by=user)
        ).order_by('-created_at')[:5]
        recent_memos = Memo.objects.filter(
            Q(recipient_users=user),
            status='sent'
        ).order_by('-sent_at')[:5]

        context.update({
            'recent_tasks': recent_tasks,
            'recent_memos': recent_memos,
        })
        return render(request, 'dashboard/general_dashboard.html', context)
