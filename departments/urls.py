from django.urls import path
from . import views

app_name = 'departments'

urlpatterns = [
    path('', views.department_list_view, name='list'),
    path('<int:pk>/', views.department_detail_view, name='detail'),
    path('create/', views.department_create_view, name='create'),
    path('<int:pk>/edit/', views.department_edit_view, name='edit'),
]
