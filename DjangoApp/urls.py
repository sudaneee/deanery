from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', lambda request: redirect('dashboard:home'), name='home'),
    path('accounts/', include('accounts.urls', namespace='accounts')),
    path('dashboard/', include('dashboard.urls', namespace='dashboard')),
    path('communications/', include('communications.urls', namespace='communications')),
    path('memos/', include('memos.urls', namespace='memos')),
    path('documents/', include('documents.urls', namespace='documents')),
    path('workflows/', include('workflows.urls', namespace='workflows')),
    path('meetings/', include('meetings.urls', namespace='meetings')),
    path('tasks/', include('tasks.urls', namespace='tasks')),
    path('notifications/', include('notifications.urls', namespace='notifications')),
    path('reports/', include('reports.urls', namespace='reports')),
    path('departments/', include('departments.urls', namespace='departments')),
    path('audit/', include('audit.urls', namespace='audit')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
