from django.db import models
from django.conf import settings

class QuestType(models.Model):
    """Справочник типа квестов. Только для тавернщика"""
    name = models.CharField(
        max_length=50,
        unique=True,
    )

    display_name = models.CharField(max_length=100)

    def __str__(self) -> str:
        return self.display_name

class Quest(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = "available", "доступен"
        IN_PROGRESS = "in_progress", "В процессе"
        COMPLETED = "completed", "Завершён"
        FAILED = "failed", "Провален"
        CANCELLED = "Cancelled", "Отменён"

    title = models.CharField(max_length=200)
    description = models.TextField()
    quest_type = models.ForeignKey(QuestType, on_delete=models.PROTECT)
    min_level = models.PositiveIntegerField(default=1)
    reward = models.PositiveIntegerField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.AVAILABLE,
    )

    executor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='quests',
    )

    monster_name = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f'{self.title} ({self.get_status_display()})' # type: ignore навзание + статус

class Report(models.Model):
    class Result(models.TextChoices):
        SUCCESS = 'success', 'Успех'
        FAILED = 'failed', 'Провал'

    quest = models.OneToOneField(
        Quest,
        on_delete=models.CASCADE,
        related_name='repots',
    )

    adventurer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reports',
    )

    result = models.CharField(max_length=10, choices=Result.choices)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.quest.title} ({self.get_result_display()})" # type: ignore навзание квеста + человекоподобный вывод результата
