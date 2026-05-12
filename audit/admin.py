from django.contrib import admin
from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'module', 'description', 'ip_address', 'timestamp')
    list_filter = ('action', 'module')
    search_fields = ('description', 'user__username')
    date_hierarchy = 'timestamp'
    readonly_fields = ('user', 'action', 'description', 'module', 'object_id', 'object_repr', 'ip_address', 'timestamp')
