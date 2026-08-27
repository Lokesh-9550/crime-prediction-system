#!/usr/bin/env python
"""Management CLI used by the Docker entrypoint and for local operations.

Commands::

    python manage.py wait-db       # block until the database is reachable
    python manage.py init-db       # create database tables
    python manage.py ensure-model  # train the model if no artifact exists
    python manage.py seed          # seed sample incidents (if the table is empty)
    python manage.py retrain        # regenerate data + retrain the model

Heavy imports (pandas / scikit-learn) are done lazily inside each command so
lightweight commands like ``wait-db`` start instantly.
"""
import argparse
import os
import sys
import time

from app.config import Config


def _database_url():
    return Config().DATABASE_URL


def cmd_wait_db(args):
    """Block until the database accepts a connection (no-op for SQLite)."""
    from sqlalchemy import create_engine, text

    url = _database_url()
    if url.startswith("sqlite"):
        print("Using SQLite - no wait required.")
        return 0

    deadline = time.time() + args.timeout
    last_error = None
    while time.time() < deadline:
        try:
            probe = create_engine(url, pool_pre_ping=True)
            with probe.connect() as connection:
                connection.execute(text("SELECT 1"))
            probe.dispose()
            print("Database is ready.")
            return 0
        except Exception as exc:  # noqa: BLE001 - retry on any connection error
            last_error = exc
            print("Waiting for database... (%s)" % type(exc).__name__)
            time.sleep(2)

    print(
        "ERROR: database not reachable after %ds: %s" % (args.timeout, last_error),
        file=sys.stderr,
    )
    return 1


def cmd_init_db(args):
    """Create all database tables."""
    from app.db import init_db, init_engine

    init_engine(_database_url())
    init_db()
    print("Database tables are ready.")
    return 0


def cmd_ensure_model(args):
    """Generate data + train the model if no artifact exists yet."""
    cfg = Config()
    if os.path.exists(cfg.MODEL_PATH) and not args.force:
        print("Model already present at %s (use --force to retrain)." % cfg.MODEL_PATH)
        return 0

    from ml.generate_data import generate_dataset
    from ml.train import train

    print("Generating synthetic dataset...")
    generate_dataset(cfg.DATASET_PATH)
    print("Training model (this can take ~30-60s on first boot)...")
    metrics, model_path = train(dataset_path=cfg.DATASET_PATH, model_dir=cfg.MODEL_DIR)
    print("Model trained (accuracy=%.4f) -> %s" % (metrics["accuracy"], model_path))
    return 0


def cmd_seed(args):
    """Seed the database with sample incidents if it is empty."""
    from app.db import init_db, init_engine
    from app.seed import seed_incidents

    init_engine(_database_url())
    init_db()
    inserted = seed_incidents(sample_size=args.sample)
    print("Seed complete: inserted %d incidents." % inserted)
    return 0


def cmd_retrain(args):
    """Regenerate the dataset and retrain the model from scratch."""
    cfg = Config()
    from ml.generate_data import generate_dataset
    from ml.train import train

    generate_dataset(cfg.DATASET_PATH, per_category=args.per_category)
    metrics, model_path = train(dataset_path=cfg.DATASET_PATH, model_dir=cfg.MODEL_DIR)
    print("Retrained (accuracy=%.4f) -> %s" % (metrics["accuracy"], model_path))
    return 0


def build_parser():
    parser = argparse.ArgumentParser(description="Crime Prediction System management CLI.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    wait = subparsers.add_parser("wait-db", help="Wait until the database is reachable.")
    wait.add_argument("--timeout", type=int, default=60, help="Max seconds to wait.")
    wait.set_defaults(func=cmd_wait_db)

    init = subparsers.add_parser("init-db", help="Create database tables.")
    init.set_defaults(func=cmd_init_db)

    ensure = subparsers.add_parser("ensure-model", help="Train the model if missing.")
    ensure.add_argument("--force", action="store_true", help="Retrain even if a model exists.")
    ensure.set_defaults(func=cmd_ensure_model)

    seed = subparsers.add_parser("seed", help="Seed sample incidents if the table is empty.")
    seed.add_argument("--sample", type=int, default=Config().SEED_SAMPLE_SIZE)
    seed.set_defaults(func=cmd_seed)

    retrain = subparsers.add_parser("retrain", help="Regenerate data and retrain the model.")
    retrain.add_argument("--per-category", type=int, default=220)
    retrain.set_defaults(func=cmd_retrain)

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
