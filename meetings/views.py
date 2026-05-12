from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.utils import timezone
from .models import Meeting, MeetingAttendance, MeetingMinutes
from notifications.models import Notification
from accounts.models import CustomUser
from audit.models import AuditLog


@login_required
def meeting_list_view(request):
    user = request.user
    status_filter = request.GET.get('status', '')

    if user.role in ('dean', 'deputy_dean', 'assistant_dean', 'super_admin'):
        meetings = Meeting.objects.select_related('organizer').prefetch_related('attendance_records')
    else:
        meetings = Meeting.objects.filter(attendees=user).select_related('organizer')

    if status_filter:
        meetings = meetings.filter(status=status_filter)

    meetings = meetings.order_by('-meeting_date', '-start_time')
    paginator = Paginator(meetings, 15)
    page_obj = paginator.get_page(request.GET.get('page'))

    upcoming = Meeting.objects.filter(
        attendees=user, meeting_date__gte=timezone.now().date(), status='scheduled'
    ).order_by('meeting_date', 'start_time')[:5] if user.role == 'hod' else Meeting.objects.filter(
        meeting_date__gte=timezone.now().date(), status='scheduled'
    ).order_by('meeting_date', 'start_time')[:5]

    return render(request, 'meetings/meeting_list.html', {
        'page_obj': page_obj,
        'upcoming': upcoming,
        'status_choices': Meeting.STATUS_CHOICES,
        'status_filter': status_filter,
    })


@login_required
def meeting_detail_view(request, pk):
    meeting = get_object_or_404(
        Meeting.objects.select_related('organizer').prefetch_related('attendance_records__user'),
        pk=pk
    )
    user_attendance = meeting.attendance_records.filter(user=request.user).first()
    try:
        minutes = meeting.minutes
    except MeetingMinutes.DoesNotExist:
        minutes = None
    AuditLog.log(request.user, 'view', f'Viewed meeting: {meeting.title}', module='meetings', obj=meeting, request=request)
    return render(request, 'meetings/meeting_detail.html', {
        'meeting': meeting,
        'user_attendance': user_attendance,
        'minutes': minutes,
    })


@login_required
def meeting_create_view(request):
    if request.user.role not in ('dean', 'deputy_dean', 'assistant_dean', 'super_admin'):
        messages.error(request, 'Access denied.')
        return redirect('meetings:list')

    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '')
        meeting_date = request.POST.get('meeting_date')
        start_time = request.POST.get('start_time')
        end_time = request.POST.get('end_time') or None
        location = request.POST.get('location', '')
        virtual_link = request.POST.get('virtual_link', '')
        agenda = request.POST.get('agenda', '')
        attendee_ids = request.POST.getlist('attendees')

        if not all([title, meeting_date, start_time]):
            messages.error(request, 'Please fill in all required fields.')
        else:
            meeting = Meeting.objects.create(
                title=title, description=description, organizer=request.user,
                meeting_date=meeting_date, start_time=start_time, end_time=end_time,
                location=location, virtual_link=virtual_link, agenda=agenda,
            )
            attendees = CustomUser.objects.filter(pk__in=attendee_ids, is_active=True)
            for attendee in attendees:
                MeetingAttendance.objects.create(meeting=meeting, user=attendee)
                Notification.objects.create(
                    recipient=attendee,
                    title=f'Meeting Invitation: {meeting.title}',
                    message=f'You have been invited to {meeting.title} on {meeting.meeting_date}.',
                    notification_type='meeting',
                    link=f'/meetings/{meeting.pk}/',
                )
            AuditLog.log(request.user, 'create', f'Created meeting: {meeting.title}', module='meetings', obj=meeting, request=request)
            messages.success(request, f'Meeting "{meeting.title}" scheduled successfully.')
            return redirect('meetings:detail', pk=meeting.pk)

    users = CustomUser.objects.filter(is_active=True).exclude(pk=request.user.pk).select_related('department').order_by('role', 'first_name')
    return render(request, 'meetings/meeting_form.html', {'users': users, 'title': 'Schedule Meeting'})


@login_required
def meeting_respond_view(request, pk, response):
    meeting = get_object_or_404(Meeting, pk=pk)
    attendance, _ = MeetingAttendance.objects.get_or_create(meeting=meeting, user=request.user)
    status_map = {'attending': 'attending', 'absent': 'absent', 'excused': 'excused'}
    if response in status_map:
        attendance.status = status_map[response]
        attendance.responded_at = timezone.now()
        attendance.save()
        messages.success(request, f'Response recorded: {attendance.get_status_display()}')
    return redirect('meetings:detail', pk=pk)


@login_required
def meeting_minutes_view(request, pk):
    meeting = get_object_or_404(Meeting, pk=pk)
    if request.user.role not in ('dean', 'deputy_dean', 'assistant_dean', 'super_admin'):
        messages.error(request, 'Access denied.')
        return redirect('meetings:detail', pk=pk)

    if request.method == 'POST':
        content = request.POST.get('content', '')
        minutes, _ = MeetingMinutes.objects.get_or_create(meeting=meeting, defaults={'uploaded_by': request.user})
        minutes.content = content
        if 'file' in request.FILES:
            minutes.file = request.FILES['file']
        minutes.uploaded_by = request.user
        minutes.save()
        messages.success(request, 'Meeting minutes saved.')
        return redirect('meetings:detail', pk=pk)

    try:
        minutes = meeting.minutes
    except MeetingMinutes.DoesNotExist:
        minutes = None
    return render(request, 'meetings/meeting_minutes_form.html', {'meeting': meeting, 'minutes': minutes})
