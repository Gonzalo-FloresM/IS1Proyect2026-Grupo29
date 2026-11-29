from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from is1proyect2026_grupo29.models import Pregunta


class IAStrategy(ABC):
    """Interfaz intercambiable de generación de contenido."""

    nombre: str

    @abstractmethod
    def generar_respuesta(self, pregunta: "Pregunta") -> str:
        """Genera el texto de respuesta para una pregunta."""


class EstrategiaRemota(IAStrategy):
    """Base para proveedores remotos con cliente inyectable."""

    def __init__(self, cliente: Any | None = None):
        self.cliente = cliente

    def generar_respuesta(self, pregunta: "Pregunta") -> str:
        prompt = f"{pregunta.titulo}: {pregunta.texto}"

        if self.cliente is None:
            return f"[{self.nombre}] {prompt}"

        return str(self.cliente.generar(prompt))
