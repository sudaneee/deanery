from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import FileResponse, Http404
from .models import Document, DocumentCategory, DocumentDownload
from .forms import DocumentForm
from audit.models import AuditLog


@login_required
def document_list_view(request):
    search = request.GET.get('search', '')
    category = request.GET.get('category', '')
    dept = request.GET.get('department', '')
    file_type = request.GET.get('file_type', '')

    docs = Document.objects.filter(is_active=True).select_related('uploaded_by', 'category', 'department')

    # Filter by permission
    user = request.user
    if user.role not in ('dean', 'deputy_dean', 'assistant_dean', 'super_admin', 'faculty_officer'):
        docs = docs.filter(Q(permission_level='all') | Q(department=user.department))

    if search:
        docs = docs.filter(Q(title__icontains=search) | Q(description__icontains=search))
    if category:
        docs = docs.filter(category_id=category)
    if dept:
        docs = docs.filter(department_id=dept)
    if file_type:
        docs = docs.filter(file_type=file_type)

    docs = docs.order_by('-created_at')
    paginator = Paginator(docs, 20)
    page_obj = paginator.get_page(request.GET.get('page'))

    from departments.models import Department
    context = {
        'page_obj': page_obj,
        'categories': DocumentCategory.objects.all(),
        'departments': Department.objects.filter(is_active=True),
        'search': search,
        'category': category,
        'dept': dept,
        'file_type': file_type,
        'file_types': Document.objects.values_list('file_type', flat=True).distinct(),
    }
    return render(request, 'documents/document_list.html', context)


@login_required
def document_upload_view(request):
    if request.method == 'POST':
        form = DocumentForm(request.POST, request.FILES)
        if form.is_valid():
            doc = form.save(commit=False)
            doc.uploaded_by = request.user
            if doc.file:
                doc.filename = doc.file.name.split('/')[-1]
                doc.file_type = doc.filename.split('.')[-1].upper() if '.' in doc.filename else ''
                try:
                    doc.file_size = doc.file.size
                except Exception:
                    doc.file_size = 0
            doc.save()
            AuditLog.log(request.user, 'upload', f'Uploaded document: {doc.title}', module='documents', obj=doc, request=request)
            messages.success(request, f'Document "{doc.title}" uploaded successfully.')
            return redirect('documents:list')
    else:
        form = DocumentForm()
    return render(request, 'documents/document_form.html', {'form': form, 'title': 'Upload Document'})


@login_required
def document_detail_view(request, pk):
    doc = get_object_or_404(Document, pk=pk, is_active=True)
    AuditLog.log(request.user, 'view', f'Viewed document: {doc.title}', module='documents', obj=doc, request=request)
    return render(request, 'documents/document_detail.html', {'doc': doc})


@login_required
def document_download_view(request, pk):
    doc = get_object_or_404(Document, pk=pk, is_active=True)
    try:
        response = FileResponse(doc.file.open('rb'), as_attachment=True, filename=doc.filename)
        doc.download_count += 1
        doc.save(update_fields=['download_count'])
        DocumentDownload.objects.create(document=doc, user=request.user)
        AuditLog.log(request.user, 'download', f'Downloaded document: {doc.title}', module='documents', obj=doc, request=request)
        return response
    except Exception:
        raise Http404("File not found.")


@login_required
def document_delete_view(request, pk):
    doc = get_object_or_404(Document, pk=pk)
    if not (request.user.is_super_admin or doc.uploaded_by == request.user):
        messages.error(request, 'Access denied.')
        return redirect('documents:list')
    if request.method == 'POST':
        doc.is_active = False
        doc.save(update_fields=['is_active'])
        AuditLog.log(request.user, 'delete', f'Deleted document: {doc.title}', module='documents', obj=doc, request=request)
        messages.success(request, 'Document removed successfully.')
        return redirect('documents:list')
    return render(request, 'documents/document_confirm_delete.html', {'doc': doc})
