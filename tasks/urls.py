from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ProjectViewSet, TaskCommentViewSet, TaskViewSet, UserRegistrationView

router = DefaultRouter()
router.register("projects", ProjectViewSet, basename="project")
router.register("tasks", TaskViewSet, basename="task")
router.register("comments", TaskCommentViewSet, basename="comment")

urlpatterns = [
    path("auth/register/", UserRegistrationView.as_view(), name="register"),
    path("", include(router.urls)),
]
