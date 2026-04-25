from rest_framework import permissions

from .models import Project


class IsProjectParticipant(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if isinstance(obj, Project):
            project = obj
        elif hasattr(obj, "project"):
            project = obj.project
        elif hasattr(obj, "task"):
            project = obj.task.project
        else:
            return False
        return project.participants.filter(pk=request.user.pk).exists()


class ProjectPermission(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        is_participant = obj.participants.filter(pk=request.user.pk).exists()
        if request.method in permissions.SAFE_METHODS:
            return is_participant
        return obj.creator_id == request.user.id


class TaskPermission(permissions.BasePermission):
    message = "You do not have permission to modify this task."

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        user = request.user
        project = obj.project
        if not project.participants.filter(pk=user.pk).exists():
            return False

        if request.method in permissions.SAFE_METHODS:
            return True

        if project.creator_id == user.id:
            return True

        if request.method == "DELETE":
            return obj.author_id == user.id

        if request.method in ("PUT", "PATCH"):
            incoming_fields = set(request.data.keys())
            if obj.assignee_id == user.id and incoming_fields.issubset(
                {"status", "priority"}
            ):
                return True
            if obj.author_id == user.id and incoming_fields.issubset({"description"}):
                return True
        return False


class TaskCommentPermission(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        project = obj.task.project
        if not project.participants.filter(pk=request.user.pk).exists():
            return False
        if request.method in permissions.SAFE_METHODS:
            return True
        if project.creator_id == request.user.id:
            return True
        return obj.author_id == request.user.id
