.PHONY: setup seed run clean

setup:
	python3 -m venv venv
	. venv/bin/activate && pip install -r requirements.txt
	@echo ""
	@echo "✅ Entorno listo. Ahora configura tu .env:"
	@echo "   cp .env.example .env"
	@echo "   Genera tu SECRET_KEY con:"
	@echo '   python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"'

migrate:
	. venv/bin/activate && python manage.py migrate

seed:
	. venv/bin/activate && python manage.py seed_world_class

run:
	. venv/bin/activate && python manage.py runserver

admin:
	. venv/bin/activate && python manage.py createsuperuser

clean:
	rm -rf db.sqlite3 __pycache__ apps/*/__pycache__ apps/*/migrations/__pycache__
