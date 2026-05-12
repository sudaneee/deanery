from django.contrib import admin
from .models import WorkflowRequest, WorkflowStep


class WorkflowStepInline(admin.TabularInline):
    model = WorkflowStep
    extra = 0


@admin.register(WorkflowRequest)
class WorkflowRequestAdmin(admin.ModelAdmin):
    list_display = ('reference_number', 'title', 'request_type', 'status', 'submitted_by', 'department', 'created_at')
    list_filter = ('status', 'request_type', 'priority')
    search_fields = ('title', 'reference_number')
    date_hierarchy = 'created_at'
    inlines = [WorkflowStepInline]
