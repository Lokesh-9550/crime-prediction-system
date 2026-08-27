"""Application factory."""
from flask import Flask, jsonify
from flask_cors import CORS

from app.api import register_blueprints
from app.config import Config
from app.db import SessionLocal, init_engine
from app.errors import register_error_handlers


def create_app(config=None):
    """Create and configure the Flask application.

    Parameters
    ----------
    config : Config, optional
        A configuration instance. Defaults to a fresh :class:`Config` that reads
        the current environment.
    """
    app = Flask(__name__)
    cfg = config or Config()
    app.config.from_object(cfg)

    # Preserve key order in JSON responses (nicer for the API + docs).
    app.json.sort_keys = False

    # Bind the database engine/session to the configured URL.
    init_engine(app.config["DATABASE_URL"])

    # Enable CORS for the API (used during local `vite` development; in Docker
    # nginx reverse-proxies /api so requests are same-origin).
    CORS(app, resources={r"/api/*": {"origins": app.config.get("CORS_ORIGINS", "*")}})

    register_error_handlers(app)
    register_blueprints(app)

    @app.teardown_appcontext
    def _remove_session(exception=None):  # noqa: ARG001 - Flask passes the exception
        SessionLocal.remove()

    @app.get("/")
    def index():
        return jsonify(
            {
                "name": "Crime Occurrence & Incident Prediction API",
                "status": "running",
                "endpoints": [
                    "/api/health",
                    "/api/predict",
                    "/api/incidents",
                    "/api/stats",
                    "/api/model/info",
                ],
            }
        )

    return app
