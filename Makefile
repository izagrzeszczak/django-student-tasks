.PHONY: help venv install migrate superuser run

PYTHON ?= python
VENV_DIR ?= .venv

help:
	@echo "Użycie:"
	@echo "  make venv       - tworzy środowisko w .venv"
	@echo "  make install    - instaluje zależności"
	@echo "  make migrate    - makemigrations + migrate"
	@echo "  make superuser  - tworzy konto admin"
	@echo "  make run        - uruchamia serwer"

venv:
	$(PYTHON) -m venv $(VENV_DIR)

install: venv
	$(VENV_DIR)/bin/pip install -r requirements.txt

migrate:
	$(VENV_DIR)/bin/$(PYTHON) manage.py makemigrations
	$(VENV_DIR)/bin/$(PYTHON) manage.py migrate

superuser:
	$(VENV_DIR)/bin/$(PYTHON) manage.py createsuperuser

run:
	$(VENV_DIR)/bin/$(PYTHON) manage.py runserver
