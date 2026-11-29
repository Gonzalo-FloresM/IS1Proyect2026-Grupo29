from typing import TYPE_CHECKING

from is1proyect2026_grupo29.strategies.base import IAStrategy

if TYPE_CHECKING:
    from is1proyect2026_grupo29.models import Pregunta


class LocalModelStrategy(IAStrategy):
    """Estrategia local determinista, sin dependencias externas."""

    nombre = "local"

    def generar_respuesta(self, pregunta: "Pregunta") -> str:
        return f"[local] {pregunta.titulo}: {pregunta.texto}"
