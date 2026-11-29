from is1proyect2026_grupo29.strategies.base import EstrategiaRemota, IAStrategy
from is1proyect2026_grupo29.strategies.gemini import GeminiStrategy
from is1proyect2026_grupo29.strategies.local import LocalModelStrategy
from is1proyect2026_grupo29.strategies.openai import OpenAIStrategy

ESTRATEGIAS: dict[str, type[IAStrategy]] = {
    "openai": OpenAIStrategy,
    "gemini": GeminiStrategy,
    "local": LocalModelStrategy,
}

__all__ = [
    "ESTRATEGIAS",
    "EstrategiaRemota",
    "GeminiStrategy",
    "IAStrategy",
    "LocalModelStrategy",
    "OpenAIStrategy",
    "crear_strategy",
]


def crear_strategy(nombre: str) -> IAStrategy:
    try:
        clase = ESTRATEGIAS[nombre]
    except KeyError as error:
        raise ValueError(f"Proveedor de IA desconocido: {nombre}") from error

    return clase()
