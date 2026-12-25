from django.db import models #через него объявляем поля моделей связи между таблицами и ограничениями
from django.conf import settings #объект для доступа к настройкам django

class QuestType(models.Model):
    """Справочник типа квестов. Только для тавернщика"""
    name = models.CharField(
        max_length=50,
        unique=True,
    ) #название квеста должно быть оригинальным

    display_name = models.CharField(max_length=100)

    def __str__(self) -> str:
        return self.display_name

#основная модель всей апки
class Quest(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = "available", "доступен"
        IN_PROGRESS = "in_progress", "В процессе"
        COMPLETED = "completed", "Завершён"
        FAILED = "failed", "Провален"
        CANCELLED = "Cancelled", "Отменён"

    title = models.CharField(max_length=200) #такое же поле из символов но с ограничениями
    description = models.TextField() #описание задания
    quest_type = models.ForeignKey(QuestType, on_delete=models.PROTECT) 
    #on_delete - protect т.к. если мы удалим тип квеста с ним остануться связанные задания у нас всё полетит(существующие квесты). 
    min_level = models.PositiveIntegerField(default=1) #min lvl персонажа для выполнения квестов
    reward = models.PositiveIntegerField() #награда за выполнение задания
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.AVAILABLE,
    )

    executor = models.ForeignKey(
        settings.AUTH_USER_MODEL, #связываем с users.User моделью
        on_delete=models.SET_NULL, #квест остаётся в бд после удаления пользователя но полсе исполнителя остаётся null удаление пользователя не должно удалять всю историю квестов, это работает так что джанго видит что у связи стоит SET_NULL, и потом во всех квестах где у нас стоит определённый id исполнителя он ставит NULL
        null=True, #разрешаем хранить NULL в соответствующем столбце
        blank=True, #разрешаем сотаавялть поле пустым при валидации
        related_name='quests', #я не очень понял для чего это конкретно нужно но я так понял чтобы типо можно было ходить и туда и сюда по БД. reverse relation у нас по Foreign Key'ю пользователь связан с квестом допустим. и мы можем сдеалть quests.user() - пользователя который начинает выполнять квест. user.quests.all() - все квесты пользователя
    )

    monster_name = models.CharField(max_length=100, blank=True) #это для монстра из днд апи
    created_at = models.DateTimeField(auto_now_add=True) #при первом сохранении объекта делаем time.Now() (грубо говоря)

    def __str__(self) -> str:
        return f'{self.title} ({self.get_status_display()})' # type: ignore навзание + статус

#отчёт о выполнении квестов
class Report(models.Model):
    class Result(models.TextChoices):
        SUCCESS = 'success', 'Успех'
        FAILED = 'failed', 'Провал'

    quest = models.OneToOneField( #связь с квестом
        Quest,
        on_delete=models.CASCADE, #какскадное удаление - если удалить quest удаляться все отчёты логично
        related_name='repots', 
    )

    adventurer = models.ForeignKey(
        settings.AUTH_USER_MODEL, #связь с пользователем
        on_delete=models.CASCADE, #здесь разница с executor'ом в том что здесь уже у нас все отчёты удаляться(зачем нам хранить их если пользователь удалён)
        related_name='reports',
    )

    result = models.CharField(max_length=10, choices=Result.choices)
    comment = models.TextField() #текстовое поля для коммов к БД
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.quest.title} ({self.get_result_display()})" # type: ignore навзание квеста + человекоподобный вывод результата