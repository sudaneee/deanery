from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from .models import AuditLog


@login_required
def audit_log_view(request):
    if not (request.user.is_super_admin or request.user.role == 'dean'):
        messages.error(request, 'Access denied.')
        from django.shortcuts import redirect
        return redirect('dashboard:home')

    search = request.GET.get('search', '')
    action_filter = request.GET.get('action', '')
    module_filter = request.GET.get('module', '')

    logs = AuditLog.objects.select_related('user').order_by('-timestamp')

    if search:
        logs = logs.filter(Q(description__icontains=search) | Q(user__username__icontains=search))
    if action_filter:
        logs = logs.filter(action=action_filter)
    if module_filter:
        logs = logs.filter(module=module_filter)

    paginator = Paginator(logs, 50)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'audit/audit_log.html', {
        'page_obj': page_obj,
        'action_choices': AuditLog.ACTION_CHOICES,
        'modules': AuditLog.objects.values_list('module', flat=True).distinct(),
        'search': search,
        'action_filter': action_filter,
        'module_filter': module_filter,
    })
