from django.urls import path
from . import views

app_name = 'workflows'

urlpatterns = [
    path('', views.workflow_list_view, name='list'),
    path('create/', views.workflow_create_view, name='create'),
    path('<int:pk>/', views.workflow_detail_view, name='detail'),
    path('<int:pk>/action/<str:action>/', views.workflow_action_view, name='action'),
    path('pending/', views.pending_approvals_view, name='pending'),
]
