from django.contrib.auth import get_user_model
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics, permissions, viewsets

from .filters import TaskFilter
from .models import Project, Task, TaskComment
from .permissions import ProjectPermission, TaskCommentPermission, TaskPermission
from .serializers import (
    ProjectSerializer,
    TaskCommentSerializer,
    TaskSerializer,
    UserRegistrationSerializer,
)

User = get_user_model()


class UserRegistrationView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]


class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer
    permission_classes = [ProjectPermission]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name", "description"]
    ordering_fields = ["created_at", "name"]
    ordering = ["-created_at"]

    def get_queryset(self):
        return (
            Project.objects.filter(participants=self.request.user)
            .select_related("creator")
            .prefetch_related("participants")
            .distinct()
        )


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [TaskPermission]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = TaskFilter
    search_fields = ["title", "description"]
    ordering_fields = ["deadline", "created_at", "priority", "status"]
    ordering = ["deadline", "-created_at"]

    def get_queryset(self):
        return (
            Task.objects.filter(project__participants=self.request.user)
            .select_related("project", "author", "assignee")
            .distinct()
        )

    def perform_create(self, serializer):
        project = serializer.validated_data["project"]
        if not project.participants.filter(pk=self.request.user.pk).exists():
            raise permissions.PermissionDenied(
                "Only project participants can create tasks in this project."
            )
        serializer.save()


class TaskCommentViewSet(viewsets.ModelViewSet):
    serializer_class = TaskCommentSerializer
    permission_classes = [TaskCommentPermission]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ["task"]
    ordering_fields = ["created_at"]
    ordering = ["created_at"]

    def get_queryset(self):
        return (
            TaskComment.objects.filter(task__project__participants=self.request.user)
            .select_related("author", "task", "task__project")
            .distinct()
        )

    def perform_create(self, serializer):
        task = serializer.validated_data["task"]
        if not task.project.participants.filter(pk=self.request.user.pk).exists():
            raise permissions.PermissionDenied(
                "Only project participants can comment on this task."
            )
        serializer.save()
