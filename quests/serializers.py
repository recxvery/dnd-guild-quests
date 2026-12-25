from rest_framework import serializers
from .models import Quest, QuestType, Report

class QuestTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuestType
        fields = ["id", "name", "display_name"]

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

        read_only_fields = ["status", "executor", "monster_name", "created_at"]

class ReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = Report
        fields = ["quest", "adventurer", "result", "comment", "created_at"]
        read_only_fields = ["adventurer", "created_at"]
