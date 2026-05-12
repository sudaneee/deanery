from django.db import models
from django.conf import settings
from django.utils import timezone


class MemoCategory(models.Model):
    name = models.CharField(max_length=100)
    color = models.CharField(max_length=7, default='#1a3a5c')  # hex color

    class Meta:
        verbose_name_plural = 'Memo Categories'

    def __str__(self):
        return self.name


class Memo(models.Model):
    PRIORITY_CHOICES = [
        ('urgent', 'Urgent'),
        ('important', 'Important'),
        ('normal', 'Normal'),
    ]
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('sent', 'Sent'),
        ('acknowledged', 'Acknowledged'),
        ('recalled', 'Recalled'),
    ]

    reference_number = models.CharField(max_length=50, unique=True, blank=True)
    title = models.CharField(max_length=300)
    content = models.TextField()
    category = models.ForeignKey(MemoCategory, on_delete=models.SET_NULL, null=True, blank=True)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='normal')
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='draft')
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_memos'
    )
    recipient_departments = models.ManyToManyField(
        'departments.Department',
        blank=True,
        related_name='received_memos'
    )
    recipient_users = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name='received_memos'
    )
    requires_acknowledgement = models.BooleanField(default=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'priority']),
            models.Index(fields=['created_by']),
        ]

    def __str__(self):
        return f"{self.reference_number} - {self.title}"

    def save(self, *args, **kwargs):
        if not self.reference_number:
            year = timezone.now().year
            count = Memo.objects.filter(created_at__year=year).count() + 1
            self.reference_number = f"MEMO/{year}/{count:04d}"
        super().save(*args, **kwargs)

    def acknowledgement_count(self):
        return self.acknowledgements.count()

    def is_acknowledged_by(self, user):
        return self.acknowledgements.filter(user=user).exists()

    @property
    def priority_badge_class(self):
        badges = {'urgent': 'danger', 'important': 'warning', 'normal': 'info'}
        return badges.get(self.priority, 'secondary')


class MemoAttachment(models.Model):
    memo = models.ForeignKey(Memo, on_delete=models.CASCADE, related_name='attachments')
    file = models.FileField(upload_to='memo_attachments/')
    filename = models.CharField(max_length=255)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.filename


class MemoAcknowledgement(models.Model):
    memo = models.ForeignKey(Memo, on_delete=models.CASCADE, related_name='acknowledgements')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    acknowledged_at = models.DateTimeField(auto_now_add=True)
    comments = models.TextField(blank=True)

    class Meta:
        unique_together = ('memo', 'user')

    def __str__(self):
        return f"{self.user} acknowledged {self.memo}"
