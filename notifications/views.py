from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Notification


@login_required
def notification_list_view(request):
    notifications = Notification.objects.filter(
        recipient=request.user
    ).order_by('-created_at')

    type_filter = request.GET.get('type', '')
    if type_filter:
        notifications = notifications.filter(notification_type=type_filter)

    # Mark all visible ones as read
    unread_ids = [n.pk for n in notifications if not n.is_read]
    if unread_ids:
        Notification.objects.filter(pk__in=unread_ids).update(is_read=True, read_at=timezone.now())

    return render(request, 'notifications/notification_list.html', {
        'notifications': notifications,
        'type_choices': Notification.TYPE_CHOICES,
        'type_filter': type_filter,
    })


@login_required
def mark_read_view(request, pk):
    notification = get_object_or_404(Notification, pk=pk, recipient=request.user)
    notification.mark_as_read()
    if notification.link:
        return redirect(notification.link)
    return redirect('notifications:list')


@login_required
def mark_all_read_view(request):
    Notification.objects.filter(recipient=request.user, is_read=False).update(
        is_read=True, read_at=timezone.now()
    )
    messages.success(request, 'All notifications marked as read.')
    return redirect('notifications:list')


@login_required
def clear_notifications_view(request):
    if request.method == 'POST':
        Notification.objects.filter(recipient=request.user, is_read=True).delete()
        messages.success(request, 'Read notifications cleared.')
    return redirect('notifications:list')
