import django_filters
from .models import Quest

class QuestFilter(django_filters.FilterSet): #класс для фильтрации
    class Meta:
        model = Quest
        fields = ["status", "quest_type", "min_level", "executor"]  #вписываем поля для фильтрации
 