import django_filters
from .models import Quest


class QuestFilter(django_filters.FilterSet):
    available_for_me = django_filters.BooleanFilter(method="filter_available_for_me")

    class Meta:
        model = Quest
        fields = ["status", "quest_type", "min_level", "executor"]

    def filter_available_for_me(self, queryset, name, value):
        if not value:
            return queryset
        user = self.request.user
        if not user.is_authenticated:
            return queryset.none()
        return queryset.filter(
            status=Quest.Status.AVAILABLE,
            min_level__lte=user.level,
        )
