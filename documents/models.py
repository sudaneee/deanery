from django.db import models
from django.conf import settings


class DocumentCategory(models.Model):
    name = models.CharField(max_length=100)
    icon = models.CharField(max_length=50, default='bi-folder')

    class Meta:
        verbose_name_plural = 'Document Categories'

    def __str__(self):
        return self.name


class Document(models.Model):
    PERMISSION_CHOICES = [
        ('all', 'All Users'),
        ('dean_office', 'Dean Office Only'),
        ('department', 'Department Only'),
        ('hod', 'HODs Only'),
    ]

    title = models.CharField(max_length=300)
    description = models.TextField(blank=True)
    file = models.FileField(upload_to='documents/')
    filename = models.CharField(max_length=255, blank=True)
    file_size = models.PositiveIntegerField(default=0)  # bytes
    file_type = models.CharField(max_length=10, blank=True)
    category = models.ForeignKey(DocumentCategory, on_delete=models.SET_NULL, null=True, blank=True)
    department = models.ForeignKey(
        'departments.Department',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='documents'
    )
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='uploaded_documents'
    )
    permission_level = models.CharField(max_length=20, choices=PERMISSION_CHOICES, default='all')
    version = models.PositiveIntegerField(default=1)
    download_count = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['department', 'category']),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if self.file and not self.filename:
            self.filename = self.file.name.split('/')[-1]
            self.file_type = self.filename.split('.')[-1].upper() if '.' in self.filename else ''
            try:
                self.file_size = self.file.size
            except Exception:
                self.file_size = 0
        super().save(*args, **kwargs)

    def get_file_icon(self):
        icons = {
            'PDF': 'bi-file-earmark-pdf text-danger',
            'DOCX': 'bi-file-earmark-word text-primary',
            'DOC': 'bi-file-earmark-word text-primary',
            'XLSX': 'bi-file-earmark-excel text-success',
            'XLS': 'bi-file-earmark-excel text-success',
            'PNG': 'bi-file-earmark-image text-info',
            'JPG': 'bi-file-earmark-image text-info',
            'JPEG': 'bi-file-earmark-image text-info',
        }
        return icons.get(self.file_type, 'bi-file-earmark')

    def get_file_size_display(self):
        size = self.file_size
        if size < 1024:
            return f"{size} B"
        elif size < 1024 * 1024:
            return f"{size / 1024:.1f} KB"
        else:
            return f"{size / (1024 * 1024):.1f} MB"


class DocumentVersion(models.Model):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='versions')
    file = models.FileField(upload_to='document_versions/')
    version_number = models.PositiveIntegerField()
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-version_number']

    def __str__(self):
        return f"{self.document.title} v{self.version_number}"


class DocumentDownload(models.Model):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='downloads')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    downloaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} downloaded {self.document}"
