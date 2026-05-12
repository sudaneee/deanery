from django.contrib import admin
from .models import Thread, Message, MessageAttachment, MessageReceipt, StarredThread


@admin.register(Thread)
class ThreadAdmin(admin.ModelAdmin):
    list_display = ('subject', 'created_by', 'is_group', 'created_at')
    list_filter = ('is_group', 'is_archived')
    search_fields = ('subject',)


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('thread', 'sender', 'created_at')
    list_filter = ('created_at',)
