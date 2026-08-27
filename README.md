# Crime Occurrence & Incident Prediction System

> An end-to-end machine-learning application that classifies free-text incident
> reports into crime categories — NLP + scikit-learn behind a Flask REST API,
> backed by MySQL, with a React analytics dashboard. Runs with a single command.

<p>
  <img alt="Python" src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white">
  <img alt="Flask" src="https://img.shields.io/badge/Flask-3.x-000000?logo=flask&logoColor=white">
  <img alt="scikit-learn" src="https://img.shields.io/badge/scikit--learn-1.5-F7931E?logo=scikitlearn&logoColor=white">
  <img alt="React" src="https://img.shields.io/badge/React-18-20232A?logo=react&logoColor=61DAFB">
  <img alt="Vite" src="https://img.shields.io/badge/Vite-5-646CFF?logo=vite&logoColor=white">
  <img alt="MySQL" src="https://img.shields.io/badge/MySQL-8-4479A1?logo=mysql&logoColor=white">
  <img alt="Docker" src="https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white">
  <img alt="License" src="https://img.shields.io/badge/License-MIT-3b5bdb">
</p>

## Overview

This project is a complete, reproducible data-and-ML pipeline wrapped in a
production-style web application. It collects and preprocesses historical
incident data, tokenizes the free-text descriptions with an NLP pipeline, trains
a classification model to predict the incident category, and exposes real-time
inference through a Flask REST API. Predictions and incidents are stored in
MySQL and visualized in a React dashboard.

Because there is no openly redistributable crime-report corpus, the project
ships a **synthetic data generator** that produces a realistic, labelled dataset
locally. This keeps the whole system fully offline and reproducible — no API
keys and no data downloads are required. See
[A note on the data](#a-note-on-the-data).

## Features

- **Real-time prediction** — submit an incident description and get the predicted
  category, a confidence score, and a full probability breakdown.
- **NLP pipeline** — text cleaning, tokenization and stop-word removal feeding a
  TF-IDF vectorizer (unigrams + bigrams).
- **Trained classifier** — a TF-IDF + Logistic Regression pipeline with
  calibrated `predict_proba` confidence, persisted with `joblib`.
- **Reproducible dataset** — a seeded synthetic generator with 8 crime
  categories and varied, templated descriptions.
- **REST API** — predict, list/create incidents, aggregate stats, model info and
  health, with consistent JSON errors.
- **MySQL persistence** — incidents stored via SQLAlchemy (SQLite fallback for
  local dev and tests).
- **Analytics dashboard** — category distribution, incidents over time, model
  metrics and a live API/model status indicator.
- **One-command run** — `docker compose up --build` builds and wires everything;
  the model trains automatically on first boot.
- **Tested** — a pytest suite that runs fully offline (SQLite + a tiny model).

## Architecture

```mermaid
flowchart LR
    subgraph ML["ML pipeline (offline, reproducible)"]
        A["Synthetic data<br/>generator"] --> B["Clean + tokenize<br/>(NLP)"]
        B --> C["TF-IDF features"]
        C --> D["Logistic Regression"]
        D --> E["model.joblib<br/>metrics.json"]
    end

    E --> F["Flask REST API<br/>(gunicorn :8002)"]
    F <--> G[("MySQL")]
    H["React + Vite SPA"] -->|/api| I["nginx :80"]
    I -->|proxy /api| F

    classDef store fill:#eef1f6,stroke:#cbd5e1,color:#0f1729;
    class E,G store;
```

- On first boot the **backend** waits for MySQL, creates tables, runs the ML
  pipeline (generate → train), seeds sample incidents, and starts gunicorn.
- The **frontend** is built to static files and served by **nginx**, which also
  reverse-proxies `/api` to the backend — so the browser makes same-origin
  requests and there are no CORS issues in production.

## How the ML works

The pipeline is intentionally simple, well-understood and fast to train:

1. **Generate** — `ml/generate_data.py` builds a seeded, balanced synthetic
   dataset: an incident `description` plus structured fields (`location`,
   `occurred_at`) and a ground-truth `category` label. Templates and vocabulary
   give each category a distinctive signal, with neutral filler clauses for
   realistic noise.
2. **Clean & tokenize (NLP)** — `ml/preprocess.py` lower-cases text, normalises
   separators, keeps alphabetic tokens, drops short tokens and common English
   stop-words. This same `tokenize` function is plugged into the vectorizer, so
   training and inference share one source of truth.
3. **Vectorize** — a `TfidfVectorizer` (unigrams + bigrams) turns tokens into
   TF-IDF features.
4. **Train & evaluate** — `ml/train.py` fits a `LogisticRegression` on a
   stratified train split, evaluates on the held-out test split, and prints an
   accuracy + per-class `classification_report`.
5. **Persist** — the fitted `Pipeline` is saved to `MODEL_DIR/model.joblib` and
   a metrics summary to `MODEL_DIR/metrics.json`.
6. **Serve** — `ml/predict.py` loads the pipeline once and returns the predicted
   category, its confidence (max class probability) and the full ranked
   probability list.

## Tech Stack

| Layer            | Technologies                                                        |
| ---------------- | ------------------------------------------------------------------- |
| Data & ML        | Python, Pandas, NumPy, scikit-learn (TF-IDF, Logistic Regression), joblib |
| NLP              | Custom tokenizer: lower-case, punctuation strip, stop-word removal  |
| API              | Flask 3 (app factory + blueprints), flask-cors, gunicorn            |
| Database         | MySQL 8 via SQLAlchemy + PyMySQL (SQLite for local dev / tests)      |
| Frontend         | React 18, Vite 5, axios, Recharts                                   |
| Serving / DevOps | Docker, Docker Compose, nginx (SPA + API reverse-proxy)             |
| Testing          | pytest                                                              |

## Quick Start (Docker)

The only requirement is Docker with the Compose plugin.

```bash
docker compose up --build
```

Then open:

| What          | URL                                          |
| ------------- | -------------------------------------------- |
| App (UI)      | http://localhost:3002                        |
| API health    | http://localhost:8002/api/health             |
| Model info    | http://localhost:8002/api/model/info         |

> **First boot is slower.** The backend generates the dataset and trains the
> model before serving traffic (roughly 30–60 seconds). The trained model is
> stored in a named Docker volume, so later starts are fast. While it trains,
> `/api/health` reports `model_loaded: false` and the UI shows a "degraded"
> status — this clears automatically once training completes.

To stop and remove everything (including the DB + model volumes):

```bash
docker compose down -v
```

## Local Development

Prefer running the pieces directly? Each side runs on its own.

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Uses a local SQLite database by default (no MySQL needed).
python manage.py init-db        # create tables
python manage.py ensure-model   # generate data + train the model (first time)
python manage.py seed           # add sample incidents

# Run the API (http://localhost:8002)
gunicorn --bind 0.0.0.0:8002 wsgi:app
# ...or for hot-reload during development:
# flask --app wsgi:app run --port 8002 --debug
```

To point the backend at MySQL instead of SQLite, set `DATABASE_URL`:

```bash
export DATABASE_URL="mysql+pymysql://root:password@localhost:3306/crime"
```

### Frontend

```bash
cd frontend
npm install
npm run dev     # http://localhost:5173  (proxies /api -> http://localhost:8002)
```

### Retraining the model

```bash
cd backend
python manage.py retrain            # regenerate dataset + retrain
# or use the Makefile:
make retrain
# individual steps:
python -m ml.generate_data --per-category 220
python -m ml.train
```

## API Reference

Base path: `/api`. All responses are JSON. Errors use the shape
`{"error": {"code": "...", "message": "..."}}`.

| Method | Endpoint            | Description                                             |
| ------ | ------------------- | ------------------------------------------------------- |
| POST   | `/api/predict`      | Predict a category for a description (persists by default). |
| GET    | `/api/incidents`    | List incidents (`?limit=`, `?category=`), newest first. |
| POST   | `/api/incidents`    | Create an incident (runs prediction, stores it).        |
| GET    | `/api/stats`        | Dashboard aggregates (distribution, over-time, totals). |
| GET    | `/api/model/info`   | Trained-model metrics summary.                          |
| GET    | `/api/health`       | Service health (`db`, `model_loaded`).                  |

### `POST /api/predict`

Request:

```json
{
  "description": "A suspect smashed a car window and stole a laptop from the seat.",
  "location": "Oak Street",
  "occurred_at": "2026-02-14T21:30:00",
  "persist": true
}
```

Response:

```json
{
  "predicted_category": "Theft",
  "confidence": 0.87,
  "probabilities": [
    { "category": "Theft", "probability": 0.87 },
    { "category": "Burglary", "probability": 0.06 },
    { "category": "Robbery", "probability": 0.03 }
  ],
  "incident_id": 301,
  "persisted": true
}
```

### `GET /api/incidents?limit=50&category=Theft`

```json
{
  "count": 1,
  "incidents": [
    {
      "id": 301,
      "description": "A suspect smashed a car window and stole a laptop...",
      "category": null,
      "predicted_category": "Theft",
      "confidence": 0.87,
      "location": "Oak Street",
      "occurred_at": "2026-02-14T21:30:00",
      "created_at": "2026-02-15T09:12:04"
    }
  ]
}
```

### `GET /api/stats`

```json
{
  "total_incidents": 301,
  "model_accuracy": 0.973,
  "category_distribution": [
    { "category": "Theft", "count": 44 },
    { "category": "Assault", "count": 39 }
  ],
  "incidents_over_time": [
    { "date": "2026-01-03", "count": 3 },
    { "date": "2026-01-04", "count": 5 }
  ]
}
```

### `GET /api/health`

```json
{ "status": "ok", "db": "up", "model_loaded": true }
```

## Running Tests

The suite runs fully offline: an in-memory SQLite database and a tiny model
trained inside a fixture. No MySQL required.

```bash
cd backend
pip install -r requirements.txt
pytest
```

Coverage includes: synthetic data generation, NLP preprocessing, model
training + inference on an obvious example, and the `/api/predict`,
`/api/incidents`, `/api/stats`, `/api/model/info` and `/api/health` endpoints.

## Project Structure

```
crime-prediction-system/
├── backend/
│   ├── app/
│   │   ├── __init__.py         # create_app (Flask factory)
│   │   ├── config.py           # env-driven config (DB URL, MODEL_DIR, CORS)
│   │   ├── db.py               # SQLAlchemy engine/session + Incident model
│   │   ├── errors.py           # consistent JSON error handlers
│   │   ├── services.py         # prediction + persistence service layer
│   │   ├── seed.py             # seed sample incidents from the dataset
│   │   └── api/                # blueprints: health, predict, incidents, stats, model
│   ├── ml/
│   │   ├── generate_data.py    # synthetic labelled dataset generator
│   │   ├── preprocess.py       # NLP: clean + tokenize
│   │   ├── model.py            # TF-IDF + Logistic Regression pipeline
│   │   ├── train.py            # train / evaluate / persist
│   │   └── predict.py          # load model + inference
│   ├── tests/                  # pytest suite (offline, SQLite + tiny model)
│   ├── manage.py               # CLI: wait-db, init-db, ensure-model, seed, retrain
│   ├── wsgi.py                 # gunicorn entrypoint
│   ├── entrypoint.sh           # container startup orchestration
│   ├── requirements.txt
│   ├── Makefile
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── api/client.js        # axios API client (baseURL = /api)
│   │   ├── components/          # Sidebar, badges, charts, states
│   │   ├── views/               # Predict, Incidents, Dashboard
│   │   ├── lib/                 # category colours + formatters
│   │   ├── App.jsx
│   │   └── index.css            # design system
│   ├── vite.config.js           # dev proxy /api -> :8002
│   ├── nginx.conf               # SPA fallback + /api reverse-proxy
│   └── Dockerfile               # multi-stage: node build -> nginx
├── docker-compose.yml
├── .env.example
└── README.md
```

## Screenshots

_Screenshots are not included in the repository. Run `docker compose up --build`
and open http://localhost:3002 to explore the Predict, Incidents and Dashboard
views live._

## A note on the data

The dataset in this project is **synthetic**. It is generated locally by
`ml/generate_data.py` using category-specific templates and vocabulary. This is
a deliberate design choice so the project is fully reproducible and runs offline
with no external datasets or API keys. The synthetic descriptions are realistic
enough to demonstrate the full pipeline (data → NLP → model → API → UI), and the
same code would apply to a real, labelled incident dataset by swapping the
generation step for a data-loading step.

## Author

**Puttam Lokesh**

- GitHub: [@Lokesh-9550](https://github.com/Lokesh-9550)
- Email: [puttamlokesh9550@gmail.com](mailto:puttamlokesh9550@gmail.com)
- LinkedIn: [puttam-lokesh](https://www.linkedin.com/in/puttam-lokesh-73ab87268)

## License

Released under the [MIT License](LICENSE). Copyright (c) 2025 Puttam Lokesh.
