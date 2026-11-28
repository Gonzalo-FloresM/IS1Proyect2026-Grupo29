from abc import ABC, abstractmethod
from app.models.autor import Autor, Usuario, Admin, AgenteIA
from app.models.foro import Respuesta
from app.patterns.strategy import IAStrategy, OpenAIStrategy, GeminiStrategy, LocalModelStrategy


class FabricaAutor(ABC):
    """Interfaz Abstract Factory para desacoplar la creación de Autores."""

    @abstractmethod
    def crear_autor(self, **kwargs) -> Autor:
        pass


class FabricaUser(FabricaAutor):
    """Fábrica concreta para instanciar Usuario o Admin."""

    def crear_autor(self, correo_electronico: str, contrasena: str, es_admin: bool = False) -> Autor:
        if es_admin:
            return Admin(correo_electronico=correo_electronico, contrasena=contrasena)
        return Usuario(correo_electronico=correo_electronico, contrasena=contrasena)


class FabricaAgIA(FabricaAutor):
    """Fábrica concreta para instanciar AgenteIA con su estrategia configurada."""

    ESTRATEGIAS_DISPONIBLES = {
        "openai": OpenAIStrategy,
        "gemini": GeminiStrategy,
        "local": LocalModelStrategy,
    }

    def crear_autor(self, proveedor: str = "openai", strategy: IAStrategy = None) -> AgenteIA:
        if strategy is not None:
            return AgenteIA(strategy=strategy)
        clase_estrategia = self.ESTRATEGIAS_DISPONIBLES.get(proveedor.lower())
        if not clase_estrategia:
            raise ValueError(f"Proveedor de IA no soportado: {proveedor}")
        return AgenteIA(strategy=clase_estrategia())


class RespuestaFactory:
    """Factory Method que abstrae a Respuesta de la clase concreta de Autor."""

    @staticmethod
    def crear_respuesta(autor: Autor, pregunta, texto: str = None) -> Respuesta:
        return autor.generar_respuesta(pregunta=pregunta, texto=texto)