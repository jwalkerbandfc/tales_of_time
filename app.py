"""
app.py — Flask application factory for Tales of Time.

Uses the factory pattern so the app can be created with different
configs (development, testing, production) without side effects.
"""

import os
from flask import Flask


def create_app(config_overrides: dict = None) -> Flask:
    """
    Create and configure the Flask application.

    Args:
        config_overrides: Optional dict of config values (used in tests).

    Returns:
        Configured Flask app instance.
    """
    app = Flask(
        __name__,
        template_folder="views/templates",
        static_folder="static",
    )

    # ── Configuration ──────────────────────────────────────────────────────
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "tales-of-time-dev-key")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
        "DATABASE_URL",
        "sqlite:///instance/tales_of_time.db"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if config_overrides:
        app.config.update(config_overrides)

    # ── Database initialisation ────────────────────────────────────────────
    from models.models import init_database
    init_database(app)

    # ── Blueprints ─────────────────────────────────────────────────────────
    from views.views import bp
    app.register_blueprint(bp)

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(debug=True)