from django.contrib import admin
from .models import Document, DocumentCategory, DocumentVersion, DocumentDownload


@admin.register(DocumentCategory)
class DocumentCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'icon')


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'department', 'uploaded_by', 'file_type', 'download_count', 'created_at')
    list_filter = ('category', 'department', 'file_type')
    search_fields = ('title', 'description')
    date_hierarchy = 'created_at'
