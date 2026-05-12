from django.db import models
from django.conf import settings


class Meeting(models.Model):
    STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('ongoing', 'Ongoing'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('postponed', 'Postponed'),
    ]
    RECURRENCE_CHOICES = [
        ('none', 'No Recurrence'),
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
    ]

    title = models.CharField(max_length=300)
    description = models.TextField(blank=True)
    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='organized_meetings'
    )
    attendees = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through='MeetingAttendance',
        related_name='attending_meetings'
    )
    meeting_date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField(null=True, blank=True)
    location = models.CharField(max_length=200, blank=True)
    virtual_link = models.URLField(blank=True)
    agenda = models.TextField(blank=True)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='scheduled')
    recurrence = models.CharField(max_length=10, choices=RECURRENCE_CHOICES, default='none')
    reminder_sent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-meeting_date', '-start_time']
        indexes = [
            models.Index(fields=['meeting_date', 'status']),
        ]

    def __str__(self):
        return f"{self.title} - {self.meeting_date}"

    @property
    def status_badge_class(self):
        badges = {
            'scheduled': 'primary',
            'ongoing': 'success',
            'completed': 'secondary',
            'cancelled': 'danger',
            'postponed': 'warning',
        }
        return badges.get(self.status, 'secondary')


class MeetingAttendance(models.Model):
    STATUS_CHOICES = [
        ('invited', 'Invited'),
        ('attending', 'Attending'),
        ('absent', 'Absent'),
        ('excused', 'Excused'),
    ]

    meeting = models.ForeignKey(Meeting, on_delete=models.CASCADE, related_name='attendance_records')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='invited')
    responded_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        unique_together = ('meeting', 'user')

    def __str__(self):
        return f"{self.user} - {self.meeting} ({self.status})"


class MeetingMinutes(models.Model):
    meeting = models.OneToOneField(Meeting, on_delete=models.CASCADE, related_name='minutes')
    content = models.TextField(blank=True)
    file = models.FileField(upload_to='meeting_minutes/', null=True, blank=True)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'Meeting Minutes'

    def __str__(self):
        return f"Minutes for {self.meeting}"
