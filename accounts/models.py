from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('super_admin', 'Super Admin'),
        ('dean', 'Dean'),
        ('deputy_dean', 'Deputy Dean'),
        ('assistant_dean', 'Assistant Dean'),
        ('faculty_officer', 'Faculty Officer'),
        ('hod', 'Head of Department'),
        ('admin_staff', 'Administrative Staff'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='admin_staff')
    department = models.ForeignKey(
        'departments.Department',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='members'
    )
    phone = models.CharField(max_length=20, blank=True)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    bio = models.TextField(blank=True)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        indexes = [
            models.Index(fields=['role']),
        ]

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

    @property
    def is_dean(self):
        return self.role == 'dean'

    @property
    def is_deputy_dean(self):
        return self.role == 'deputy_dean'

    @property
    def is_assistant_dean(self):
        return self.role == 'assistant_dean'

    @property
    def is_hod(self):
        return self.role == 'hod'

    @property
    def is_super_admin(self):
        return self.role == 'super_admin' or self.is_superuser

    @property
    def is_faculty_officer(self):
        return self.role == 'faculty_officer'

    @property
    def is_admin_staff(self):
        return self.role == 'admin_staff'

    @property
    def can_approve(self):
        return self.role in ('dean', 'deputy_dean', 'assistant_dean', 'super_admin')

    @property
    def avatar_url(self):
        if self.avatar:
            return self.avatar.url
        return '/static/images/default-avatar.png'

    def get_dashboard_url(self):
        return '/dashboard/'
