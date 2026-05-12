from django.urls import path
from . import views

app_name = 'memos'

urlpatterns = [
    path('', views.memo_list_view, name='list'),
    path('create/', views.memo_create_view, name='create'),
    path('<int:pk>/', views.memo_detail_view, name='detail'),
    path('<int:pk>/edit/', views.memo_edit_view, name='edit'),
    path('<int:pk>/acknowledge/', views.memo_acknowledge_view, name='acknowledge'),
    path('<int:pk>/send/', views.memo_send_view, name='send'),
]
