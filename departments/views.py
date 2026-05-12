from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count
from .models import Department
from .forms import DepartmentForm
from audit.models import AuditLog


@login_required
def department_list_view(request):
    departments = Department.objects.annotate(member_count=Count('members')).order_by('name')
    return render(request, 'departments/department_list.html', {'departments': departments})


@login_required
def department_detail_view(request, pk):
    dept = get_object_or_404(Department, pk=pk)
    members = dept.members.filter(is_active=True).order_by('role', 'first_name')
    recent_memos = dept.received_memos.order_by('-created_at')[:5]
    recent_docs = dept.documents.filter(is_active=True).order_by('-created_at')[:5]
    pending_workflows = dept.workflow_requests.filter(status='pending').count()
    return render(request, 'departments/department_detail.html', {
        'dept': dept,
        'members': members,
        'recent_memos': recent_memos,
        'recent_docs': recent_docs,
        'pending_workflows': pending_workflows,
    })


@login_required
def department_create_view(request):
    if not request.user.is_super_admin:
        messages.error(request, 'Access denied.')
        return redirect('departments:list')

    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            dept = form.save()
            AuditLog.log(request.user, 'create', f'Created department {dept.name}', module='departments', obj=dept, request=request)
            messages.success(request, f'Department "{dept.name}" created successfully.')
            return redirect('departments:detail', pk=dept.pk)
    else:
        form = DepartmentForm()
    return render(request, 'departments/department_form.html', {'form': form, 'title': 'Create Department'})


@login_required
def department_edit_view(request, pk):
    if not request.user.is_super_admin:
        messages.error(request, 'Access denied.')
        return redirect('departments:list')

    dept = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        form = DepartmentForm(request.POST, instance=dept)
        if form.is_valid():
            form.save()
            AuditLog.log(request.user, 'update', f'Updated department {dept.name}', module='departments', obj=dept, request=request)
            messages.success(request, 'Department updated successfully.')
            return redirect('departments:detail', pk=dept.pk)
    else:
        form = DepartmentForm(instance=dept)
    return render(request, 'departments/department_form.html', {'form': form, 'title': f'Edit: {dept.name}', 'dept': dept})
