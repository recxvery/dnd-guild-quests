from .dnd_client import get_random_monster_name
from .exceptions import ExternalAPIError, QuestBusinessError
from .models import Quest, Report
from django.db import transaction
from django.contrib.auth import get_user_model

User = get_user_model()

def create_quest(title, description, quest_type, min_level, reward, user=None) -> Quest:
    if user and user.role != User.Role.TAVERN_KEEPER:
        raise QuestBusinessError(detail="Только тавернщик может создавать квесты.")
    try:
        monster = get_random_monster_name()
    except (ConnectionError, ValueError) as e: #перехватываем ошиибку, вместо неё выбрасываем ExternalAPIError
        raise ExternalAPIError(detail=str(e))

    quest = Quest.objects.create(
        title=title,
        description=description,
        quest_type=quest_type,
        min_level=min_level,
        reward=reward,
        monster_name=monster
    ) #По сути равно INTSERT INTO quests_quest в SQL. Создаём и сразу сохраняем вт аблицу

    return quest


def take_quest(quest_id, user):
    #проверка роли сразу
    if user.role != User.Role.ADVENTURER:
        raise QuestBusinessError(detail="Только авантюрист может брать квесты")

    with transaction.atomic(): #входим в контекст в транзакции. всё что будет дальше передаём туда
        quest = Quest.objects.select_for_update().get(id=quest_id) #select_for_update - блокируем строку до завершения транзакции, get(id=quest_io) - конкретный квест находим по ID, Quest.objects - обращаемся к таблице квестов Блокировка нужна так как может быть такое что два авантюриста захотят взять один и тот же квест. select_for_update - блокирует запрос до окончания первой транзакции
        user = User.objects.select_for_update().get(id=user.id)
        #тоже самое что и выше у пользователя моаксимум может быть 3 квеста. Допустим у него 2 квеста и мы с хирургической точности ещё отправляем 2 запроса на новый квест. У нас будет гонка данных.
        if quest.status != Quest.Status.AVAILABLE:
            raise QuestBusinessError(detail="Квест уже недоступен")

        if quest.executor is not None:
            raise QuestBusinessError(detail="Квест уже взят другим")

        if user.level < quest.min_level:
            raise QuestBusinessError(detail="Уровень слишком низкий")

        #считаем активные кветсы для пользователя через джанго орм
        active_count = Quest.objects.filter(
            executor=user, #оставляем квесты ток назначенные этому пользователю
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
        raise QuestBusinessError(detail="Result должен быть failed или success")

    if user.role != User.Role.ADVENTURER:
        raise QuestBusinessError(detail="Только авантюрист может завершать квесты.")

    with transaction.atomic():
        quest = Quest.objects.select_for_update().get(id=quest_id)

        if quest.status != Quest.Status.IN_PROGRESS:
            raise QuestBusinessError(detail="Квест не в работе.")

        if quest.executor_id != user.id:
            raise QuestBusinessError(detail="Это не ваш квест.")

        Report.objects.create(
            quest=quest,
            adventurer=user,
            result=result,
            comment=comment,
        )

        if result == Report.Result.SUCCESS:
            quest.status = Quest.Status.COMPLETED
        else:
            quest.status = Quest.Status.FAILED
        quest.save(update_fields=["status"])

    return quest

def cancel_quest(quest_id, user):
    if user.role != User.Role.TAVERN_KEEPER:
        raise QuestBusinessError(detail="Только тавернщик может отменять квесты.")

    with transaction.atomic():
        quest = Quest.objects.select_for_update().get(id=quest_id)

        if quest.status != Quest.Status.AVAILABLE:
            raise QuestBusinessError(detail="Можно отменить только доступный квест.")

        quest.status = Quest.Status.CANCELLED
        quest.save(update_fields=["status"]) 

    return quest