import django_filters

from .models import Task


class TaskFilter(django_filters.FilterSet):
    deadline_from = django_filters.DateFilter(field_name="deadline", lookup_expr="gte")
    deadline_to = django_filters.DateFilter(field_name="deadline", lookup_expr="lte")

    class Meta:
        model = Task
        fields = {
            "project": ["exact"],
            "status": ["exact"],
            "priority": ["exact"],
            "assignee": ["exact"],
            "deadline": ["exact"],
        }
