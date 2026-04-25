from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Project, Task, TaskComment

User = get_user_model()


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ("id", "username", "email", "password")
        read_only_fields = ("id",)

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class UserShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "email")
        read_only_fields = fields


class ProjectSerializer(serializers.ModelSerializer):
    creator = UserShortSerializer(read_only=True)
    participants = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        many=True,
        required=False,
    )

    class Meta:
        model = Project
        fields = (
            "id",
            "name",
            "description",
            "creator",
            "participants",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "creator", "created_at", "updated_at")

    def create(self, validated_data):
        participants = validated_data.pop("participants", [])
        project = Project.objects.create(
            creator=self.context["request"].user,
            **validated_data,
        )
        participant_ids = {user.id for user in participants}
        participant_ids.add(project.creator_id)
        project.participants.set(User.objects.filter(id__in=participant_ids))
        return project

    def update(self, instance, validated_data):
        participants = validated_data.pop("participants", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if participants is not None:
            participant_ids = {user.id for user in participants}
            participant_ids.add(instance.creator_id)
            instance.participants.set(User.objects.filter(id__in=participant_ids))
        return instance


class TaskSerializer(serializers.ModelSerializer):
    author = UserShortSerializer(read_only=True)
    project = serializers.PrimaryKeyRelatedField(queryset=Project.objects.all())
    assignee = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())

    class Meta:
        model = Task
        fields = (
            "id",
            "project",
            "title",
            "description",
            "priority",
            "status",
            "deadline",
            "author",
            "assignee",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "author", "created_at", "updated_at")

    def validate(self, attrs):
        project = attrs.get("project", getattr(self.instance, "project", None))
        assignee = attrs.get("assignee", getattr(self.instance, "assignee", None))

        if project and assignee and not project.participants.filter(pk=assignee.pk).exists():
            raise serializers.ValidationError(
                {"assignee": "Assignee must be a participant of the selected project."}
            )
        return attrs

    def create(self, validated_data):
        return Task.objects.create(author=self.context["request"].user, **validated_data)


class TaskCommentSerializer(serializers.ModelSerializer):
    author = UserShortSerializer(read_only=True)
    task = serializers.PrimaryKeyRelatedField(queryset=Task.objects.all())

    class Meta:
        model = TaskComment
        fields = ("id", "task", "author", "text", "created_at", "updated_at")
        read_only_fields = ("id", "author", "created_at", "updated_at")

    def create(self, validated_data):
        return TaskComment.objects.create(
            author=self.context["request"].user, **validated_data
        )
