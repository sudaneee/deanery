from django.contrib import admin
from .models import Meeting, MeetingAttendance, MeetingMinutes


class MeetingAttendanceInline(admin.TabularInline):
    model = MeetingAttendance
    extra = 0


@admin.register(Meeting)
class MeetingAdmin(admin.ModelAdmin):
    list_display = ('title', 'organizer', 'meeting_date', 'start_time', 'status')
    list_filter = ('status', 'meeting_date')
    search_fields = ('title', 'description')
    date_hierarchy = 'meeting_date'
    inlines = [MeetingAttendanceInline]
