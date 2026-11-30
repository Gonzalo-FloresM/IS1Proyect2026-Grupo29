import os

import click
from flask import Flask, g
from sqlalchemy import select, text

from is1proyect2026_grupo29.config import Config, config_by_name
from is1proyect2026_grupo29.database import get_db_session
from is1proyect2026_grupo29.extensions import db
from is1proyect2026_grupo29.models import Admin, Autor, User
from is1proyect2026_grupo29.routes.categorias import categorias_bp
from is1proyect2026_grupo29.routes.preguntas import preguntas_bp
from is1proyect2026_grupo29.routes.respuestas import respuestas_bp
from is1proyect2026_grupo29.routes.tags import tags_bp
from is1proyect2026_grupo29.routes.usuarios import usuarios_bp
from is1proyect2026_grupo29.routes.votos import votos_bp
from is1proyect2026_grupo29.web import usuario_actual
from is1proyect2026_grupo29.web.admin import admin_bp
from is1proyect2026_grupo29.web.auth import auth_bp
from is1proyect2026_grupo29.web.preguntas import preguntas_web_bp
from is1proyect2026_grupo29.web.respuestas import respuestas_web_bp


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
    app.register_blueprint(auth_bp)
    app.register_blueprint(preguntas_web_bp)
    app.register_blueprint(respuestas_web_bp)
    app.register_blueprint(admin_bp)

    @app.context_processor
    def inyectar_usuario():
        usuario = usuario_actual()

        return {
            "usuario_actual": usuario,
            "es_admin": isinstance(usuario, Admin),
        }

    @app.cli.command("crear-admin")
    @click.argument("correo")
    def crear_admin(correo):
        db_session = get_db_session()
        correo = correo.strip().lower()
        usuario = db_session.query(User).filter_by(
            correo_electronico=correo
        ).first()

        if usuario is None:
            click.echo("No existe un usuario con ese correo.")
            return

        ya_admin = db_session.execute(
            select(Admin.__table__.c.id).where(
                Admin.__table__.c.id == usuario.id
            )
        ).first()

        if ya_admin is not None:
            click.echo("Ese usuario ya es administrador.")
            return

        db_session.execute(
            Autor.__table__.update()
            .where(Autor.__table__.c.id == usuario.id)
            .values(tipo=Admin.__mapper__.polymorphic_identity)
        )
        db_session.execute(
            Admin.__table__.insert().values(id=usuario.id)
        )
        db_session.commit()
        click.echo("Administrador creado correctamente.")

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
