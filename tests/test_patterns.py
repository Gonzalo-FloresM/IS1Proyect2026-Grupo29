import pytest

from is1proyect2026_grupo29.models import (
    Admin,
    AgenteIA,
    AgenteIAResponse,
    Categoria,
    Pregunta,
    Respuesta,
    Tag,
    User,
    UserResponse,
    Voto,
)
from is1proyect2026_grupo29.strategies import (
    GeminiStrategy,
    LocalModelStrategy,
    OpenAIStrategy,
    crear_strategy,
)


class ClienteFalso:
    def __init__(self, salida):
        self.salida = salida
        self.prompts = []

    def generar(self, prompt):
        self.prompts.append(prompt)
        return self.salida


def test_strategies_son_intercambiables():
    pregunta = Pregunta(titulo="Titulo", texto="Texto")

    assert OpenAIStrategy().generar_respuesta(pregunta) == "[openai] Titulo: Texto"
    assert GeminiStrategy().generar_respuesta(pregunta) == "[gemini] Titulo: Texto"
    assert LocalModelStrategy().generar_respuesta(pregunta) == (
        "[local] Titulo: Texto"
    )


def test_strategy_acepta_cliente_inyectado():
    cliente = ClienteFalso("generado")
    pregunta = Pregunta(titulo="Titulo", texto="Texto")

    respuesta = OpenAIStrategy(cliente=cliente).generar_respuesta(pregunta)

    assert respuesta == "generado"
    assert cliente.prompts == ["Titulo: Texto"]


def test_crear_strategy():
    assert isinstance(crear_strategy("openai"), OpenAIStrategy)
    assert isinstance(crear_strategy("gemini"), GeminiStrategy)
    assert isinstance(crear_strategy("local"), LocalModelStrategy)

    with pytest.raises(ValueError):
        crear_strategy("desconocido")


def test_agente_delega_en_la_strategy():
    agente = AgenteIA.generar_agente(LocalModelStrategy())
    pregunta = Pregunta(titulo="Titulo", texto="Texto")

    assert agente.estrategia == "local"
    assert agente.generar_respuesta(pregunta) == "[local] Titulo: Texto"

    agente.set_strategy(GeminiStrategy())

    assert agente.estrategia == "gemini"
    assert agente.generar_respuesta(pregunta) == "[gemini] Titulo: Texto"


def test_agente_recupera_strategy_persistida():
    agente = AgenteIA(estrategia="openai")

    assert isinstance(agente.obtener_strategy(), OpenAIStrategy)


def test_factory_method_segun_autor():
    usuario = User(correo_electronico="usuario@example.com", contrasena="clave")
    agente = AgenteIA.generar_agente(LocalModelStrategy())
    pregunta = Pregunta(titulo="Titulo", texto="Texto")

    respuesta_usuario = Respuesta.crear("Hola", pregunta, usuario)
    respuesta_agente = Respuesta.crear("Hola", pregunta, agente)

    assert isinstance(respuesta_usuario, UserResponse)
    assert isinstance(respuesta_agente, AgenteIAResponse)
    assert respuesta_usuario.tipo == "usuario"
    assert respuesta_agente.tipo == "agente_ia"
    assert respuesta_usuario.autor is usuario
    assert respuesta_agente.autor is agente


def test_calcular_puntuacion():
    respuesta = UserResponse(texto="Hola")
    respuesta.votos.append(Voto(valor=1))
    respuesta.votos.append(Voto(valor=-1))

    assert respuesta.calcular_puntuacion() == 0
    assert respuesta.puntuacion == 0


def test_usuario_genera_pregunta():
    usuario = User(correo_electronico="usuario@example.com", contrasena="clave")
    categoria = Categoria(descripcion="Python")

    pregunta = usuario.generar_pregunta("Titulo", "Texto", categoria)

    assert isinstance(pregunta, Pregunta)
    assert pregunta.usuario is usuario
    assert pregunta.categoria is categoria


def test_usuario_acepta_respuesta_y_vota():
    usuario = User(correo_electronico="usuario@example.com", contrasena="clave")
    respuesta = UserResponse(texto="Hola")

    assert usuario.aceptar_respuesta(respuesta).aceptada is True

    voto = usuario.votar(respuesta, 1)

    assert voto.valor == 1
    assert voto.usuario is usuario
    assert voto.respuesta is respuesta


def test_admin_genera_tag():
    admin = Admin(correo_electronico="admin@example.com", contrasena="clave")

    tag = admin.generar_tag("orm")

    assert isinstance(tag, Tag)
    assert tag.descripcion == "orm"
