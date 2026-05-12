from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils import timezone
from django.http import HttpResponse
from .models import Memo, MemoAttachment, MemoAcknowledgement
from .forms import MemoForm
from notifications.models import Notification
from audit.models import AuditLog


def _notify_memo_recipients(memo, sender):
    """Create notifications for all memo recipients."""
    recipients = set()
    for dept in memo.recipient_departments.all():
        for member in dept.members.filter(is_active=True):
            recipients.add(member)
    for user in memo.recipient_users.all():
        recipients.add(user)
    for recipient in recipients:
        if recipient != sender:
            Notification.objects.create(
                recipient=recipient,
                title=f'New Memo: {memo.title}',
                message=f'You have received a new {memo.get_priority_display()} memo from {sender.get_full_name()}.',
                notification_type='memo',
                link=f'/memos/{memo.pk}/',
            )


@login_required
def memo_list_view(request):
    search = request.GET.get('search', '')
    priority = request.GET.get('priority', '')
    status = request.GET.get('status', '')

    user = request.user
    if user.role in ('dean', 'deputy_dean', 'assistant_dean', 'super_admin', 'faculty_officer'):
        memos = Memo.objects.select_related('created_by', 'category').prefetch_related('recipient_departments')
    else:
        from departments.models import Department
        user_depts = user.department_id
        memos = Memo.objects.filter(
            Q(recipient_users=user) | Q(recipient_departments=user.department),
            status='sent'
        ).distinct().select_related('created_by', 'category')

    if search:
        memos = memos.filter(Q(title__icontains=search) | Q(reference_number__icontains=search) | Q(content__icontains=search))
    if priority:
        memos = memos.filter(priority=priority)
    if status:
        memos = memos.filter(status=status)

    memos = memos.order_by('-created_at')
    paginator = Paginator(memos, 15)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'page_obj': page_obj,
        'search': search,
        'priority': priority,
        'status': status,
        'priority_choices': Memo.PRIORITY_CHOICES,
        'status_choices': Memo.STATUS_CHOICES,
    }
    return render(request, 'memos/memo_list.html', context)


@login_required
def memo_detail_view(request, pk):
    memo = get_object_or_404(Memo.objects.select_related('created_by', 'category').prefetch_related(
        'recipient_departments', 'attachments', 'acknowledgements__user'
    ), pk=pk)
    user_acknowledged = memo.is_acknowledged_by(request.user)
    AuditLog.log(request.user, 'view', f'Viewed memo {memo.reference_number}', module='memos', obj=memo, request=request)
    return render(request, 'memos/memo_detail.html', {
        'memo': memo,
        'user_acknowledged': user_acknowledged,
    })


@login_required
def memo_create_view(request):
    if request.user.role not in ('dean', 'deputy_dean', 'assistant_dean', 'super_admin', 'faculty_officer'):
        messages.error(request, 'You do not have permission to create memos.')
        return redirect('memos:list')

    if request.method == 'POST':
        form = MemoForm(request.POST)
        if form.is_valid():
            memo = form.save(commit=False)
            memo.created_by = request.user
            action = request.POST.get('send')
            if action:
                memo.status = 'sent'
                memo.sent_at = timezone.now()
            memo.save()
            form.save_m2m()

            # Handle file attachments
            for f in request.FILES.getlist('attachments'):
                MemoAttachment.objects.create(memo=memo, file=f, filename=f.name)

            if memo.status == 'sent':
                _notify_memo_recipients(memo, request.user)
                AuditLog.log(request.user, 'send', f'Sent memo {memo.reference_number}', module='memos', obj=memo, request=request)
                messages.success(request, f'Memo "{memo.title}" sent successfully.')
            else:
                AuditLog.log(request.user, 'create', f'Created draft memo {memo.reference_number}', module='memos', obj=memo, request=request)
                messages.success(request, 'Memo saved as draft.')
            return redirect('memos:detail', pk=memo.pk)
    else:
        form = MemoForm()
    return render(request, 'memos/memo_form.html', {'form': form, 'title': 'Create Memo'})


@login_required
def memo_edit_view(request, pk):
    memo = get_object_or_404(Memo, pk=pk, created_by=request.user, status='draft')
    if request.method == 'POST':
        form = MemoForm(request.POST, instance=memo)
        if form.is_valid():
            memo = form.save(commit=False)
            if request.POST.get('send'):
                memo.status = 'sent'
                memo.sent_at = timezone.now()
            memo.save()
            form.save_m2m()
            if memo.status == 'sent':
                _notify_memo_recipients(memo, request.user)
                messages.success(request, 'Memo sent successfully.')
            else:
                messages.success(request, 'Draft updated.')
            return redirect('memos:detail', pk=memo.pk)
    else:
        form = MemoForm(instance=memo)
    return render(request, 'memos/memo_form.html', {'form': form, 'title': 'Edit Memo', 'memo': memo})


@login_required
def memo_acknowledge_view(request, pk):
    memo = get_object_or_404(Memo, pk=pk, status='sent')
    if request.method == 'POST':
        if not memo.is_acknowledged_by(request.user):
            MemoAcknowledgement.objects.create(
                memo=memo,
                user=request.user,
                comments=request.POST.get('comments', '')
            )
            AuditLog.log(request.user, 'update', f'Acknowledged memo {memo.reference_number}', module='memos', obj=memo, request=request)
            messages.success(request, 'Memo acknowledged successfully.')
        else:
            messages.info(request, 'You have already acknowledged this memo.')
    return redirect('memos:detail', pk=pk)


@login_required
def memo_send_view(request, pk):
    memo = get_object_or_404(Memo, pk=pk, created_by=request.user, status='draft')
    if request.method == 'POST':
        memo.status = 'sent'
        memo.sent_at = timezone.now()
        memo.save()
        _notify_memo_recipients(memo, request.user)
        AuditLog.log(request.user, 'send', f'Sent memo {memo.reference_number}', module='memos', obj=memo, request=request)
        messages.success(request, f'Memo "{memo.title}" has been sent.')
    return redirect('memos:detail', pk=pk)
