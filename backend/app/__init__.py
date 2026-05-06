"""
TaskFlow AI — Flask Application Factory
"""
import logging
import sys
from flask import Flask
from flask_cors import CORS
from .database import db
from .config import get_config


def create_app(config_name: str = "development") -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.config.from_object(get_config(config_name))

    # Logging — observability
    logging.basicConfig(
        stream=sys.stdout,
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    app.logger.setLevel(logging.INFO)

    # Extensions
    db.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # Blueprints
    from .routes.tasks import tasks_bp
    from .routes.projects import projects_bp
    from .routes.ai import ai_bp

    app.register_blueprint(tasks_bp, url_prefix="/api/tasks")
    app.register_blueprint(projects_bp, url_prefix="/api/projects")
    app.register_blueprint(ai_bp, url_prefix="/api/ai")

    # Create tables
    with app.app_context():
        db.create_all()
        app.logger.info("Database tables ensured.")

    @app.get("/api/health")
    def health():
        return {"status": "ok", "service": "taskflow-api"}

    return app
