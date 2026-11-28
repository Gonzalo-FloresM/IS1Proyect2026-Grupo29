from abc import ABC, abstractmethod


class IAStrategy(ABC):
    """Interfaz base para desacoplar AgenteIA de los proveedores LLM."""

    @abstractmethod
    def generar_contenido(self, prompt: str) -> str:
        pass

    @abstractmethod
    def generar_agente(self) -> dict:
        pass


class OpenAIStrategy(IAStrategy):
    def __init__(self, model_name: str = "gpt-4o", api_key: str = "sk-demo"):
        self.model_name = model_name
        self.api_key = api_key

    def generar_agente(self) -> dict:
        return {"proveedor": "OpenAI", "modelo": self.model_name}

    def generar_contenido(self, prompt: str) -> str:
        return f"[OpenAI - {self.model_name}] Respuesta generada para: '{prompt}'"


class GeminiStrategy(IAStrategy):
    def __init__(self, model_name: str = "gemini-2.5-pro", api_key: str = "AIza-demo"):
        self.model_name = model_name
        self.api_key = api_key

    def generar_agente(self) -> dict:
        return {"proveedor": "Google Gemini", "modelo": self.model_name}

    def generar_contenido(self, prompt: str) -> str:
        return f"[Gemini - {self.model_name}] Respuesta generada para: '{prompt}'"


class LocalModelStrategy(IAStrategy):
    def __init__(self, model_path: str = "llama-3-8b-local"):
        self.model_path = model_path

    def generar_agente(self) -> dict:
        return {"proveedor": "Local LLM", "modelo": self.model_path}

    def generar_contenido(self, prompt: str) -> str:
        return f"[LocalModel - {self.model_path}] Respuesta generada offline para: '{prompt}'"