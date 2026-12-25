from rest_framework import serializers
from .models import Quest, QuestType, Report

class QuestTypeSerializer(serializers.ModelSerializer): #ModelSerializer - специальный класс DRF, который создаёт сериализатор на основе Django модели.
    class Meta: #обычный вложенный класс для настройки сериализатора условно. QuestTypeSerializator.Meta.fields
        model = QuestType #определяем модель с которой будем работать
        fields = ["id", "name", "display_name"] #какие именно поля мы сериализуем в JSON. Джанго по умолчанию создаёт  много полей которые могут нам не понадобиться вообще. Поэтому ограничаем их  вывод


class QuestSerializer(serializers.ModelSerializer):
    class Meta:
        model = Quest
        fields = [
            "id",
            "title",
            "description",
            "quest_type",
            "min_level",
            "reward",
            "status",
            "executor",
            "monster_name",
            "created_at",
        ] 
 
        read_only_fields = ["status", "executor", "monster_name", "created_at"] #многие из этих полей меняет сам по себе наш код и мы задаём ограничение на входной JSON эти поля нельзя менять пользователю


class ReportSerializer(serializers.ModelSerializer):
    class Meta: 
        model = Report
        fields = ["quest", "adventurer", "result", "comment", "created_at"]
        read_only_fields = ["adventurer", "created_at"]