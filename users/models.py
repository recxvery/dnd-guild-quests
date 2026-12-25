from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    class Role(models.TextChoices):
        TAVERN_KEEPER = 'tavern_keeper', 'Тавернщик'
        ADVENTURER = 'adventurer', 'Авантюрист'

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.ADVENTURER
    )

    level = models.PositiveIntegerField(default=1)

    def __str__(self) -> str:
        return f"{self.username} ({self.get_role_display()})"
