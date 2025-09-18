from django.urls import path
from .views import RegisterAPIView,  LoginAPIView,TaskListCreateAPIView, TaskRetrieveUpdateDeleteAPIView

urlpatterns = [

    # Auth APIs
    path('auth/register/', RegisterAPIView.as_view(), name='user-register'),
    path('auth/login/', LoginAPIView.as_view(), name='user-login'),

    # Task APIs
    path('tasks/', TaskListCreateAPIView.as_view(), name='task-list-create'),
    path('tasks/<int:id>/', TaskRetrieveUpdateDeleteAPIView.as_view(), name='task-detail'),
]
