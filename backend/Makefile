.PHONY: help install generate-data train retrain seed test run

help:
	@echo "Targets:"
	@echo "  install        Install Python dependencies"
	@echo "  generate-data  Generate the synthetic dataset"
	@echo "  train          Train the model from the dataset"
	@echo "  retrain        Regenerate the dataset and retrain (fresh model)"
	@echo "  seed           Seed the database with sample incidents"
	@echo "  test           Run the pytest suite"
	@echo "  run            Init DB, ensure model, seed, and run gunicorn"

install:
	pip install -r requirements.txt

generate-data:
	python -m ml.generate_data

train:
	python -m ml.train

retrain:
	python manage.py retrain

seed:
	python manage.py seed

test:
	pytest

run:
	python manage.py init-db
	python manage.py ensure-model
	python manage.py seed
	gunicorn --workers 2 --threads 2 --timeout 120 --bind 0.0.0.0:8002 wsgi:app
