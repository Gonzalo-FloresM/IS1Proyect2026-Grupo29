from flask import Flask
from app.config import Config
from app.extensions import db, migrate
from app.blueprints.auth import auth_bp
from app.blueprints.foro import foro_bp


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)

    # Importar modelos para que Alembic detecte todas las tablas al migrar
    from app import models  # noqa: F401

    app.register_blueprint(auth_bp)
    app.register_blueprint(foro_bp)

    return app




























































 