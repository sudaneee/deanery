from django.urls import path
from . import views

app_name = 'communications'

urlpatterns = [
    path('', views.inbox_view, name='inbox'),
    path('compose/', views.compose_view, name='compose'),
    path('thread/<int:pk>/', views.thread_detail_view, name='thread_detail'),
    path('thread/<int:pk>/star/', views.star_thread_view, name='star_thread'),
    path('thread/<int:pk>/archive/', views.archive_thread_view, name='archive_thread'),
]
