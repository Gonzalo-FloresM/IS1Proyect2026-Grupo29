from app.patterns.factory import FabricaUser, FabricaAgIA, RespuestaFactory
from app.patterns.strategy import OpenAIStrategy, GeminiStrategy, LocalModelStrategy
from app.models import Admin, Usuario, AgenteIA, Categoria, Tag


def test_abstract_factory_autores():
    admin = FabricaUser().crear_autor("a@test.com", "123", es_admin=True)
    user = FabricaUser().crear_autor("u@test.com", "123", es_admin=False)
    agente = FabricaAgIA().crear_autor(proveedor="gemini")

    assert isinstance(admin, Admin) and admin.es_admin() is True
    assert isinstance(user, Usuario) and user.es_admin() is False
    assert isinstance(agente, AgenteIA)
    assert isinstance(agente.strategy, GeminiStrategy)


def test_strategy_intercambio_dinamico():
    agente = FabricaAgIA().crear_autor(proveedor="openai")
    assert isinstance(agente.strategy, OpenAIStrategy)

    agente.strategy = LocalModelStrategy()
    assert isinstance(agente.strategy, LocalModelStrategy)

    cat = Categoria(descripcion="Test")
    tag = Tag(descripcion="Python")
    user = FabricaUser().crear_autor("u@test.com", "123")
    preg = user.generar_pregunta("Título", "Texto", cat, [tag])

    resp = RespuestaFactory.crear_respuesta(agente, preg)
    assert "LocalModel" in resp.texto