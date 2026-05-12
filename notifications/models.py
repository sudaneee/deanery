from django.db import models
from django.conf import settings


class Notification(models.Model):
    TYPE_CHOICES = [
        ('memo', 'New Memo'),
        ('message', 'New Message'),
        ('workflow', 'Workflow Update'),
        ('task', 'Task Update'),
        ('meeting', 'Meeting Reminder'),
        ('document', 'Document Shared'),
        ('system', 'System Alert'),
        ('approval', 'Approval Required'),
    ]

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='system')
    link = models.CharField(max_length=500, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['recipient', 'is_read']),
        ]

    def __str__(self):
        return f"Notification for {self.recipient}: {self.title}"

    def mark_as_read(self):
        if not self.is_read:
            from django.utils import timezone
            self.is_read = True
            self.read_at = timezone.now()
            self.save(update_fields=['is_read', 'read_at'])

    @property
    def type_icon(self):
        icons = {
            'memo': 'bi-envelope-paper',
            'message': 'bi-chat-dots',
            'workflow': 'bi-diagram-3',
            'task': 'bi-check2-square',
            'meeting': 'bi-calendar-event',
            'document': 'bi-file-earmark',
            'system': 'bi-gear',
            'approval': 'bi-hand-thumbs-up',
        }
        return icons.get(self.notification_type, 'bi-bell')

    @property
    def type_color(self):
        colors = {
            'memo': 'primary',
            'message': 'info',
            'workflow': 'warning',
            'task': 'success',
            'meeting': 'danger',
            'document': 'secondary',
            'system': 'dark',
            'approval': 'success',
        }
        return colors.get(self.notification_type, 'secondary')
