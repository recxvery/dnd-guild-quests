.PHONY: up build down logs ps migrate makemigrations test seed shell superuser restart

up:
	docker compose up -d

build:
	docker compose up --build -d

down:
	docker compose down

restart:
	docker compose restart web

logs:
	docker compose logs -f web

ps:
	docker compose ps

migrate:
	docker compose exec web python manage.py migrate

makemigrations:
	docker compose exec web python manage.py makemigrations

test:
	docker compose exec web python manage.py test -v 1

seed:
	docker compose exec web python manage.py seed_demo

shell:
	docker compose exec web python manage.py shell

superuser:
	docker compose exec web python manage.py createsuperuser