import pytest

from is1proyect2026_grupo29 import create_app
from is1proyect2026_grupo29.config import TestingConfig
from is1proyect2026_grupo29.database.base import Base
from is1proyect2026_grupo29.models import AgenteIA


@pytest.fixture
def app():
    application = create_app(TestingConfig)
    engine = application.extensions["database_engine"]

    Base.metadata.create_all(engine)
    yield application
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def crear_categoria(client):
    def _crear(descripcion="Python"):
        response = client.post(
            "/categorias/", json={"descripcion": descripcion}
        )
        assert response.status_code == 201
        return response.get_json()

    return _crear


@pytest.fixture
def crear_usuario(client):
    def _crear(correo="usuario@example.com"):
        response = client.post(
            "/usuarios/",
            json={
                "correo_electronico": correo,
                "contrasena": "password123",
            },
        )
        assert response.status_code == 201
        return response.get_json()

    return _crear


@pytest.fixture
def crear_pregunta(client, crear_categoria, crear_usuario):
    def _crear():
        categoria = crear_categoria()
        usuario = crear_usuario()
        response = client.post(
            "/preguntas/",
            json={
                "titulo": "Titulo",
                "texto": "Texto de la pregunta",
                "categoria_id": categoria["id"],
                "usuario_id": usuario["id"],
            },
        )
        assert response.status_code == 201
        return response.get_json()

    return _crear


@pytest.fixture
def crear_respuesta(client, crear_pregunta, crear_usuario):
    def _crear():
        pregunta = crear_pregunta()
        usuario = crear_usuario("autor@example.com")
        response = client.post(
            "/respuestas/",
            json={
                "texto": "Una respuesta",
                "pregunta_id": pregunta["id"],
                "autor_id": usuario["id"],
                "tipo": "usuario",
            },
        )
        assert response.status_code == 201
        return response.get_json()

    return _crear


@pytest.fixture
def crear_agente(app):
    def _crear(estrategia="openai"):
        session_factory = app.extensions["database_session_factory"]
        with session_factory() as session:
            agente = AgenteIA(estrategia=estrategia)
            session.add(agente)
            session.commit()
            session.refresh(agente)
            return agente.id

    return _crear


@pytest.fixture
def crear_admin(app, crear_usuario):
    def _crear(correo="admin@example.com"):
        crear_usuario(correo)
        resultado = app.test_cli_runner().invoke(
            args=["crear-admin", correo]
        )
        assert resultado.exit_code == 0, resultado.output
        return correo

    return _crear
