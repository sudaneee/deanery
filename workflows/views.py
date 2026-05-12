from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils import timezone
from .models import WorkflowRequest, WorkflowStep
from notifications.models import Notification
from audit.models import AuditLog


def _create_workflow_steps(workflow):
    """Create standard approval steps for a workflow."""
    steps = [
        (1, 'Assistant Dean Review', 'assistant_dean'),
        (2, 'Deputy Dean Review', 'deputy_dean'),
        (3, 'Dean Final Approval', 'dean'),
    ]
    from accounts.models import CustomUser
    for order, name, role in steps:
        approver = CustomUser.objects.filter(role=role, is_active=True).first()
        WorkflowStep.objects.create(
            workflow=workflow,
            step_order=order,
            step_name=name,
            approver=approver,
            approver_role=role,
        )


@login_required
def workflow_list_view(request):
    user = request.user
    status_filter = request.GET.get('status', '')
    type_filter = request.GET.get('type', '')

    if user.role in ('dean', 'deputy_dean', 'assistant_dean', 'super_admin'):
        workflows = WorkflowRequest.objects.select_related('submitted_by', 'department')
    else:
        workflows = WorkflowRequest.objects.filter(submitted_by=user).select_related('submitted_by', 'department')

    if status_filter:
        workflows = workflows.filter(status=status_filter)
    if type_filter:
        workflows = workflows.filter(request_type=type_filter)

    workflows = workflows.order_by('-created_at')
    paginator = Paginator(workflows, 15)
    page_obj = paginator.get_page(request.GET.get('page'))

    pending_approvals = WorkflowStep.objects.filter(
        approver=user, status='pending'
    ).select_related('workflow').count() if user.can_approve else 0

    context = {
        'page_obj': page_obj,
        'status_filter': status_filter,
        'type_filter': type_filter,
        'status_choices': WorkflowRequest.STATUS_CHOICES,
        'type_choices': WorkflowRequest.TYPE_CHOICES,
        'pending_approvals': pending_approvals,
    }
    return render(request, 'workflows/workflow_list.html', context)


@login_required
def workflow_create_view(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        request_type = request.POST.get('request_type')
        description = request.POST.get('description', '').strip()
        priority = request.POST.get('priority', 'normal')
        deadline = request.POST.get('deadline') or None

        if not all([title, request_type, description]):
            messages.error(request, 'Please fill in all required fields.')
        else:
            workflow = WorkflowRequest.objects.create(
                title=title,
                request_type=request_type,
                description=description,
                priority=priority,
                deadline=deadline,
                submitted_by=request.user,
                department=request.user.department,
                status='pending',
            )
            if 'attachment' in request.FILES:
                workflow.attachment = request.FILES['attachment']
                workflow.save(update_fields=['attachment'])
            _create_workflow_steps(workflow)

            # Notify first step approver
            first_step = workflow.steps.order_by('step_order').first()
            if first_step and first_step.approver:
                Notification.objects.create(
                    recipient=first_step.approver,
                    title=f'Workflow Approval Required: {workflow.title}',
                    message=f'{request.user.get_full_name()} submitted a {workflow.get_request_type_display()} for your review.',
                    notification_type='approval',
                    link=f'/workflows/{workflow.pk}/',
                )

            AuditLog.log(request.user, 'create', f'Submitted workflow: {workflow.title}', module='workflows', obj=workflow, request=request)
            messages.success(request, f'Workflow request "{workflow.title}" submitted successfully.')
            return redirect('workflows:detail', pk=workflow.pk)

    from departments.models import Department
    return render(request, 'workflows/workflow_form.html', {
        'type_choices': WorkflowRequest.TYPE_CHOICES,
        'priority_choices': [('urgent', 'Urgent'), ('normal', 'Normal'), ('low', 'Low')],
        'departments': Department.objects.filter(is_active=True),
    })


@login_required
def workflow_detail_view(request, pk):
    workflow = get_object_or_404(
        WorkflowRequest.objects.select_related('submitted_by', 'department').prefetch_related('steps__approver'),
        pk=pk
    )
    user_step = workflow.steps.filter(approver=request.user, status='pending').first()
    AuditLog.log(request.user, 'view', f'Viewed workflow: {workflow.title}', module='workflows', obj=workflow, request=request)
    return render(request, 'workflows/workflow_detail.html', {
        'workflow': workflow,
        'user_step': user_step,
    })


@login_required
def workflow_action_view(request, pk, action):
    workflow = get_object_or_404(WorkflowRequest, pk=pk)
    step = get_object_or_404(WorkflowStep, workflow=workflow, approver=request.user, status='pending')

    if not request.user.can_approve:
        messages.error(request, 'You do not have permission to perform this action.')
        return redirect('workflows:detail', pk=pk)

    comments = request.POST.get('comments', '')
    step.comments = comments
    step.action_date = timezone.now()

    if action == 'approve':
        step.status = 'approved'
        step.save()
        # Check if all steps approved
        remaining = workflow.steps.filter(status='pending').count()
        if remaining == 0:
            workflow.status = 'approved'
        else:
            workflow.status = 'under_review'
            next_step = workflow.steps.filter(status='pending').order_by('step_order').first()
            if next_step and next_step.approver:
                Notification.objects.create(
                    recipient=next_step.approver,
                    title=f'Workflow Approval Required: {workflow.title}',
                    message=f'Step {step.step_order} approved. Your review is required.',
                    notification_type='approval',
                    link=f'/workflows/{workflow.pk}/',
                )
        workflow.save(update_fields=['status'])
        AuditLog.log(request.user, 'approve', f'Approved workflow step: {workflow.title}', module='workflows', obj=workflow, request=request)
        messages.success(request, 'Workflow step approved.')
    elif action == 'reject':
        step.status = 'rejected'
        step.save()
        workflow.status = 'rejected'
        workflow.save(update_fields=['status'])
        AuditLog.log(request.user, 'reject', f'Rejected workflow: {workflow.title}', module='workflows', obj=workflow, request=request)
        messages.warning(request, 'Workflow request rejected.')
    elif action == 'return':
        step.status = 'returned'
        step.save()
        workflow.status = 'returned'
        workflow.save(update_fields=['status'])
        messages.info(request, 'Workflow returned for correction.')

    # Notify submitter
    Notification.objects.create(
        recipient=workflow.submitted_by,
        title=f'Workflow Update: {workflow.title}',
        message=f'Your request has been {workflow.get_status_display()} by {request.user.get_full_name()}.',
        notification_type='workflow',
        link=f'/workflows/{workflow.pk}/',
    )
    return redirect('workflows:detail', pk=pk)


@login_required
def pending_approvals_view(request):
    if not request.user.can_approve:
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')
    pending_steps = WorkflowStep.objects.filter(
        approver=request.user, status='pending'
    ).select_related('workflow__submitted_by', 'workflow__department').order_by('-workflow__created_at')
    return render(request, 'workflows/pending_approvals.html', {'pending_steps': pending_steps})
