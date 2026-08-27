"""API blueprints registration."""
from app.api.health import health_bp
from app.api.incidents import incidents_bp
from app.api.model_info import model_bp
from app.api.predict import predict_bp
from app.api.stats import stats_bp

__all__ = ["register_blueprints"]


def register_blueprints(app):
    """Register all API blueprints under the ``/api`` prefix."""
    app.register_blueprint(health_bp, url_prefix="/api")
    app.register_blueprint(predict_bp, url_prefix="/api")
    app.register_blueprint(incidents_bp, url_prefix="/api")
    app.register_blueprint(stats_bp, url_prefix="/api")
    app.register_blueprint(model_bp, url_prefix="/api")
