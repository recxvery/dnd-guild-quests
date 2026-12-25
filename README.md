# Guild Quest Board

Сервис доски квестов гильдии на Django + DRF + PostgreSQL. Есть тавернщик и авантюристы. Тавернщик создаёт типы квестов и квесты, отменяет доступные квесты и смотрит отчёты. Авантюрист берёт квесты и завершает их с отчётом. Монстр для квеста берётся из внешнего D&D API. Для ручной проверки есть лёгкий фронтенд: одна HTML-страница `static/index.html`, её отдаёт Django по адресу `/`.

## Запуск с нуля

```powershell
cp .env.example .env
docker compose up --build
```

Перед запуском заполнить `SECRET_KEY` в `.env`.

## Миграции

Миграции применяются автоматически при старте контейнера `web`. Вручную:

```powershell
docker compose exec web python manage.py migrate
```

## Демо-пользователи

```powershell
docker compose exec web python manage.py seed_demo
```

Команду можно запускать повторно.

| Логин | Пароль | Роль | Уровень |
|---|---|---|---|
| tavern_keeper | keeper12345 | tavern_keeper | 1 |
| adventurer_rookie | adventurer12345 | adventurer | 1 |
| adventurer_veteran | adventurer12345 | adventurer | 5 |

## Тесты

```powershell
docker compose exec web python manage.py test -v 1
```

25 тестов в `quests/tests.py`, сеть не используется: внешний API замокан. Покрыты создание квеста, ошибки API (502), права ролей, взятие и завершение квестов, отмена, фильтры, отчёты, удаление типа и PATCH.

## Swagger

http://localhost:8000/api/docs/

## Эндпоинты

| Метод и путь | Роль | Что делает |
|---|---|---|
| POST /api/auth/register/ | все | регистрация |
| POST /api/auth/token/ | все | получить JWT |
| POST /api/auth/token/refresh/ | все | обновить JWT |
| GET /api/auth/me/ | авторизованные | текущий пользователь |
| GET /api/quests/ | авторизованные | список квестов с фильтрами |
| POST /api/quests/ | tavern_keeper | создать квест |
| GET /api/quests/{id}/ | авторизованные | карточка квеста |
| PUT/PATCH /api/quests/{id}/ | tavern_keeper | изменить квест |
| DELETE /api/quests/{id}/ | tavern_keeper | удалить квест |
| POST /api/quests/{id}/take/ | adventurer | взять квест |
| POST /api/quests/{id}/finish/ | adventurer | завершить квест с отчётом |
| POST /api/quests/{id}/cancel/ | tavern_keeper | отменить квест |
| GET/POST /api/quest-types/ | все / tavern_keeper | список / создать тип |
| PUT/PATCH/DELETE /api/quest-types/{id}/ | tavern_keeper | изменить / удалить тип |
| GET /api/reports/ | tavern_keeper | список отчётов |

Фильтры списка квестов: `status`, `quest_type`, `min_level`, `executor`, `available_for_me=true`.

## Статусы и переходы

Статусы: `available`, `in_progress`, `completed`, `failed`, `cancelled`.

Разрешены только переходы:

- `available` -> `in_progress` (взять квест)
- `available` -> `cancelled` (отмена)
- `in_progress` -> `completed` (успешный отчёт)
- `in_progress` -> `failed` (провальный отчёт)

Другие переходы возвращают 409.

## Принятые решения

В списке авантюрист видит доступные квесты и свои квесты, тавернщик видит все.
Активный квест — это квест в статусе `in_progress`. Больше трёх активных квестов взять нельзя.
`available_for_me=true` оставляет доступные квесты с `min_level <= level` текущего авантюриста.
`PATCH` и `PUT` квеста разрешены только в статусе `available`, иначе 409.
Тип квеста, к которому привязаны квесты, удалить нельзя, вернётся 409.
Роль выбирается при регистрации, чтобы было проще тестировать. В проде так нельзя.
От гонок защищает `transaction.atomic` и `select_for_update` на строке квеста и строке пользователя, порядок блокировок одинаковый: сначала квест, потом пользователь.
Параллельные запросы автоматическим тестом не проверялись, защита от гонок подтверждена только чтением кода.
Внешний API вызывается до создания квеста. При ошибке API клиент получает 502, квест не создаётся.
Текст отчёта обязателен. Если результат не `success` и не `failed` или текст пустой, вернётся 400.

## Что не делалось

Фронтенд — только лёгкая HTML-страница `static/index.html`.
Параллельные запросы автоматическим тестом не проверялись.
