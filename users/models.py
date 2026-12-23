from django.contrib.auth.models import AbstractUser
from django.db import models

#AbstractUser - готовый класс джанго с паролем и именем добавляем role + level

class User(AbstractUser):
    class Role(models.TextChoices):
        #текстчойчекс - представляем текстовой выбор для модели. здесь пишем название для бд и человечеитаемое навзание
        TAVERN_KEEPER = 'tavern_keeper', 'Тавернщик'
        ADVENTURER = 'adventurer', 'Авантюрист'

    role = models.CharField( 
        #текстовое поле в бд
        max_length=20,
        choices=Role.choices,
        default=Role.ADVENTURER
    )

    #уровень по умолчанию. отрицательным он быть не может
    level = models.PositiveIntegerField(default=1) 

    def __str__(self) -> str:
        return f"{self.username} ({self.get_role_display()})"