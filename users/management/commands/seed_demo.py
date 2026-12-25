from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from quests.models import Quest, QuestType

User = get_user_model()


class Command(BaseCommand):
    help = "Создаёт демо-данные для доски квестов."

    def handle(self, *args, **options):
        keeper, created = User.objects.get_or_create(
            username="tavern_keeper",
            defaults={"role": User.Role.TAVERN_KEEPER, "level": 1},
        )
        if created:
            keeper.set_password("keeper12345")
            keeper.save()

        adventurers = [
            ("adventurer_rookie", 1),
            ("adventurer_veteran", 5),
        ]
        for username, level in adventurers:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={"role": User.Role.ADVENTURER, "level": level},
            )
            if created:
                user.set_password("adventurer12345")
                user.save()

        types = [
            ("slay_monsters", "Убить монстров"),
            ("escort", "Сопровождение"),
            ("investigate", "Расследование"),
        ]
        type_objs = {}
        for name, display_name in types:
            type_objs[name], _ = QuestType.objects.get_or_create(
                name=name, defaults={"display_name": display_name}
            )

        quests = [
            {
                "title": "Гоблины у дороги",
                "description": "Прогнать гоблинов с торгового тракта.",
                "quest_type": type_objs["slay_monsters"],
                "min_level": 1,
                "reward": 50,
                "monster_name": "Goblin",
            },
            {
                "title": "Сопроводить караван",
                "description": "Довести караван купцов до соседнего города.",
                "quest_type": type_objs["escort"],
                "min_level": 2,
                "reward": 80,
                "monster_name": "Bandit",
            },
            {
                "title": "Тайна старой мельницы",
                "description": "Выяснить, почему ночью на мельнице горит свет.",
                "quest_type": type_objs["investigate"],
                "min_level": 3,
                "reward": 120,
                "monster_name": "Ogre",
            },
        ]
        for data in quests:
            Quest.objects.get_or_create(
                title=data["title"],
                defaults={k: v for k, v in data.items() if k != "title"},
            )

        self.stdout.write(
            f"seed_demo: пользователей {User.objects.count()}, "
            f"типов {QuestType.objects.count()}, квестов {Quest.objects.count()}"
        )
