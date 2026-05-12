from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from .models import Thread, Message, MessageAttachment, MessageReceipt, StarredThread
from notifications.models import Notification
from accounts.models import CustomUser
from audit.models import AuditLog


@login_required
def inbox_view(request):
    threads = Thread.objects.filter(
        participants=request.user,
        is_archived=False
    ).select_related('created_by').prefetch_related('messages').order_by('-updated_at')

    search = request.GET.get('search', '')
    if search:
        threads = threads.filter(Q(subject__icontains=search) | Q(messages__body__icontains=search)).distinct()

    # Annotate unread counts
    threads_data = []
    for thread in threads:
        last_msg = thread.get_last_message()
        unread = thread.unread_count_for(request.user)
        threads_data.append({'thread': thread, 'last_message': last_msg, 'unread': unread})

    starred_ids = StarredThread.objects.filter(user=request.user).values_list('thread_id', flat=True)
    return render(request, 'communications/inbox.html', {
        'threads_data': threads_data,
        'search': search,
        'starred_ids': list(starred_ids),
    })


@login_required
def thread_detail_view(request, pk):
    thread = get_object_or_404(Thread.objects.prefetch_related('participants', 'messages__sender', 'messages__receipts'), pk=pk)
    if request.user not in thread.participants.all():
        messages.error(request, 'Access denied.')
        return redirect('communications:inbox')

    # Mark all messages as read
    for msg in thread.messages.exclude(sender=request.user):
        MessageReceipt.objects.get_or_create(message=msg, user=request.user)

    if request.method == 'POST':
        body = request.POST.get('body', '').strip()
        if body:
            msg = Message.objects.create(thread=thread, sender=request.user, body=body)
            for f in request.FILES.getlist('attachments'):
                MessageAttachment.objects.create(message=msg, file=f, filename=f.name)
            thread.updated_at = timezone.now()
            thread.save(update_fields=['updated_at'])
            # Notify other participants
            for participant in thread.participants.exclude(pk=request.user.pk):
                Notification.objects.create(
                    recipient=participant,
                    title=f'New message in: {thread.subject}',
                    message=f'{request.user.get_full_name()} replied in the conversation.',
                    notification_type='message',
                    link=f'/communications/thread/{thread.pk}/',
                )
            return redirect('communications:thread_detail', pk=pk)

    AuditLog.log(request.user, 'view', f'Viewed thread: {thread.subject}', module='communications', request=request)
    return render(request, 'communications/thread_detail.html', {'thread': thread})


@login_required
def compose_view(request):
    if request.method == 'POST':
        subject = request.POST.get('subject', '').strip()
        body = request.POST.get('body', '').strip()
        recipient_ids = request.POST.getlist('recipients')

        if not subject or not body or not recipient_ids:
            messages.error(request, 'Please fill in all required fields.')
            return redirect('communications:compose')

        recipients = CustomUser.objects.filter(pk__in=recipient_ids, is_active=True)
        thread = Thread.objects.create(subject=subject, created_by=request.user, is_group=len(recipient_ids) > 1)
        thread.participants.add(request.user, *recipients)

        msg = Message.objects.create(thread=thread, sender=request.user, body=body)
        for f in request.FILES.getlist('attachments'):
            MessageAttachment.objects.create(message=msg, file=f, filename=f.name)

        for recipient in recipients:
            Notification.objects.create(
                recipient=recipient,
                title=f'New message: {subject}',
                message=f'You have a new message from {request.user.get_full_name()}.',
                notification_type='message',
                link=f'/communications/thread/{thread.pk}/',
            )

        AuditLog.log(request.user, 'send', f'Sent message: {subject}', module='communications', obj=thread, request=request)
        messages.success(request, 'Message sent successfully.')
        return redirect('communications:thread_detail', pk=thread.pk)

    users = CustomUser.objects.filter(is_active=True).exclude(pk=request.user.pk).select_related('department').order_by('role', 'first_name')
    return render(request, 'communications/compose.html', {'users': users})


@login_required
def star_thread_view(request, pk):
    thread = get_object_or_404(Thread, pk=pk)
    starred, created = StarredThread.objects.get_or_create(user=request.user, thread=thread)
    if not created:
        starred.delete()
    return redirect('communications:inbox')


@login_required
def archive_thread_view(request, pk):
    thread = get_object_or_404(Thread, pk=pk)
    if request.user in thread.participants.all():
        thread.is_archived = True
        thread.save(update_fields=['is_archived'])
        messages.success(request, 'Conversation archived.')
    return redirect('communications:inbox')
