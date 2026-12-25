from .dnd_client import get_random_monster_name
from rest_framework.exceptions import PermissionDenied, ValidationError
from .exceptions import ExternalAPIError, QuestBusinessError
from .models import Quest, Report
from django.db import transaction
from django.contrib.auth import get_user_model

User = get_user_model()

ALLOWED = {
    Quest.Status.AVAILABLE: {Quest.Status.IN_PROGRESS, Quest.Status.CANCELLED},
    Quest.Status.IN_PROGRESS: {Quest.Status.COMPLETED, Quest.Status.FAILED},
}

def _ensure_transition(quest, new_status):
    if new_status not in ALLOWED.get(quest.status, set()):
        raise QuestBusinessError(detail="Недопустимый переход статуса.")

def create_quest(title, description, quest_type, min_level, reward, user=None) -> Quest:
    if user and user.role != User.Role.TAVERN_KEEPER:
        raise QuestBusinessError(detail="Только тавернщик может создавать квесты.")
    try:
        monster = get_random_monster_name()
    except (ConnectionError, ValueError) as e:
        raise ExternalAPIError(detail=str(e))

    quest = Quest.objects.create(
        title=title,
        description=description,
        quest_type=quest_type,
        min_level=min_level,
        reward=reward,
        monster_name=monster
    )

    return quest

def take_quest(quest_id, user):
    if user.role != User.Role.ADVENTURER:
        raise QuestBusinessError(detail="Только авантюрист может брать квесты")

    with transaction.atomic():
        quest = Quest.objects.select_for_update().get(id=quest_id)
        user = User.objects.select_for_update().get(id=user.id)
        _ensure_transition(quest, Quest.Status.IN_PROGRESS)
        if quest.executor is not None:
            raise QuestBusinessError(detail="Квест уже взят другим")

        if user.level < quest.min_level:
            raise QuestBusinessError(detail="Уровень слишком низкий")

        active_count = Quest.objects.filter(
            executor=user,
            status=Quest.Status.IN_PROGRESS,
        ).count()

        if active_count >= 3:
            raise QuestBusinessError(detail="Нельзя иметь больше 3-ёх активных квестов")

        quest.status = Quest.Status.IN_PROGRESS
        quest.executor = user
        quest.save()

    return quest

def finish_quest(quest_id, user, result, comment):
    if result not in (Report.Result.SUCCESS, Report.Result.FAILED):
        raise ValidationError({"result": "Должен быть failed или success."})

    if not isinstance(comment, str) or not comment.strip():
        raise ValidationError({"comment": "Текст отчёта обязателен."})

    if user.role != User.Role.ADVENTURER:
        raise QuestBusinessError(detail="Только авантюрист может завершать квесты.")

    with transaction.atomic():
        quest = Quest.objects.select_for_update().get(id=quest_id)
        user = User.objects.select_for_update().get(id=user.id)

        new_status = (
            Quest.Status.COMPLETED
            if result == Report.Result.SUCCESS
            else Quest.Status.FAILED
        )
        _ensure_transition(quest, new_status)
        if quest.executor_id != user.id:
            raise PermissionDenied("Это не ваш квест.")

        Comment = comment.strip()
        Report.objects.create(
            quest=quest,
            adventurer=user,
            result=result,
            comment=Comment,
        )

        quest.status = new_status
        quest.save(update_fields=["status"])

    return quest

def cancel_quest(quest_id, user):
    if user.role != User.Role.TAVERN_KEEPER:
        raise QuestBusinessError(detail="Только тавернщик может отменять квесты.")

    with transaction.atomic():
        quest = Quest.objects.select_for_update().get(id=quest_id)

        _ensure_transition(quest, Quest.Status.CANCELLED)
        quest.status = Quest.Status.CANCELLED
        quest.save(update_fields=["status"])

    return quest
