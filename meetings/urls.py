from django.urls import path
from . import views

app_name = 'meetings'

urlpatterns = [
    path('', views.meeting_list_view, name='list'),
    path('create/', views.meeting_create_view, name='create'),
    path('<int:pk>/', views.meeting_detail_view, name='detail'),
    path('<int:pk>/respond/<str:response>/', views.meeting_respond_view, name='respond'),
    path('<int:pk>/minutes/', views.meeting_minutes_view, name='minutes'),
]
