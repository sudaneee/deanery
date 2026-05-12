from django.db import models
from django.conf import settings


class WorkflowRequest(models.Model):
    TYPE_CHOICES = [
        ('leave', 'Leave Request'),
        ('procurement', 'Procurement Request'),
        ('report', 'Department Report'),
        ('budget', 'Budget Approval'),
        ('staff', 'Staff Request'),
        ('other', 'Other'),
    ]
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('under_review', 'Under Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('returned', 'Returned for Correction'),
    ]

    reference_number = models.CharField(max_length=50, unique=True, blank=True)
    title = models.CharField(max_length=300)
    request_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='submitted_workflows'
    )
    department = models.ForeignKey(
        'departments.Department',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='workflow_requests'
    )
    attachment = models.FileField(upload_to='workflow_attachments/', null=True, blank=True)
    priority = models.CharField(
        max_length=10,
        choices=[('urgent', 'Urgent'), ('normal', 'Normal'), ('low', 'Low')],
        default='normal'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deadline = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'request_type']),
            models.Index(fields=['submitted_by']),
        ]

    def __str__(self):
        return f"{self.reference_number} - {self.title}"

    def save(self, *args, **kwargs):
        if not self.reference_number:
            from django.utils import timezone
            year = timezone.now().year
            count = WorkflowRequest.objects.filter(created_at__year=year).count() + 1
            self.reference_number = f"WF/{year}/{count:04d}"
        super().save(*args, **kwargs)

    @property
    def status_badge_class(self):
        badges = {
            'pending': 'warning',
            'under_review': 'info',
            'approved': 'success',
            'rejected': 'danger',
            'returned': 'secondary',
        }
        return badges.get(self.status, 'secondary')

    def get_current_step(self):
        return self.steps.filter(status='pending').order_by('step_order').first()

    def get_progress_percentage(self):
        total = self.steps.count()
        if total == 0:
            return 0
        completed = self.steps.filter(status__in=['approved', 'rejected']).count()
        return int((completed / total) * 100)


class WorkflowStep(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('returned', 'Returned'),
        ('skipped', 'Skipped'),
    ]

    workflow = models.ForeignKey(WorkflowRequest, on_delete=models.CASCADE, related_name='steps')
    step_order = models.PositiveIntegerField()
    step_name = models.CharField(max_length=100)
    approver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='workflow_approvals'
    )
    approver_role = models.CharField(max_length=20, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    comments = models.TextField(blank=True)
    action_date = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['step_order']
        unique_together = ('workflow', 'step_order')

    def __str__(self):
        return f"Step {self.step_order}: {self.step_name} for {self.workflow}"
