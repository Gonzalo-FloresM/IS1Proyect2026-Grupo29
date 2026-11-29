import os

from flask import Flask, g
from sqlalchemy import text

from is1proyect2026_grupo29.config import Config, config_by_name
from is1proyect2026_grupo29.database import get_db_session
from is1proyect2026_grupo29.extensions import db
from is1proyect2026_grupo29.routes.categorias import categorias_bp
from is1proyect2026_grupo29.routes.preguntas import preguntas_bp
from is1proyect2026_grupo29.routes.respuestas import respuestas_bp
from is1proyect2026_grupo29.routes.tags import tags_bp
from is1proyect2026_grupo29.routes.usuarios import usuarios_bp
from is1proyect2026_grupo29.routes.votos import votos_bp
from is1proyect2026_grupo29.web.usuarios import web_bp


def create_app(config_class=Config):
    app = Flask(__name__)

    app.config.from_object(config_class)
    db.init_app(app)

    app.register_blueprint(categorias_bp)
    app.register_blueprint(preguntas_bp)
    app.register_blueprint(tags_bp)
    app.register_blueprint(respuestas_bp)
    app.register_blueprint(votos_bp)
    app.register_blueprint(usuarios_bp)
    app.register_blueprint(web_bp)

    @app.teardown_appcontext
    def close_db_session(exception=None):
        session = g.pop("db_session", None)

        if session is not None:
            if exception is not None:
                session.rollback()

            session.close()

    @app.route("/health", methods=["GET"])
    def health_check():
        return {"status": "ok"}, 200

    @app.route("/health/db", methods=["GET"])
    def database_health_check():
        session = get_db_session()

        session.execute(text("SELECT 1"))

        return {"database": "connected"}, 200

    return app


def main(app: Flask | None = None) -> None:
    if app is None:
        nombre = os.getenv("APP_ENV", "development")
        app = create_app(config_by_name.get(nombre, Config))

    app.run(debug=app.debug, port=int(os.getenv("PORT", "5000")))
