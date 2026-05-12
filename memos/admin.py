from django.contrib import admin
from .models import Memo, MemoCategory, MemoAttachment, MemoAcknowledgement


@admin.register(MemoCategory)
class MemoCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'color')


@admin.register(Memo)
class MemoAdmin(admin.ModelAdmin):
    list_display = ('reference_number', 'title', 'priority', 'status', 'created_by', 'created_at')
    list_filter = ('status', 'priority', 'category')
    search_fields = ('title', 'reference_number', 'content')
    date_hierarchy = 'created_at'
