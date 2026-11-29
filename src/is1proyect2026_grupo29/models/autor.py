from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from is1proyect2026_grupo29.database.base import Base
from is1proyect2026_grupo29.models.categoria import Categoria
from is1proyect2026_grupo29.models.pregunta import Pregunta
from is1proyect2026_grupo29.models.respuesta import (
    AgenteIAResponse,
    Respuesta,
    UserResponse,
)
from is1proyect2026_grupo29.models.tag import Tag
from is1proyect2026_grupo29.models.voto import Voto
from is1proyect2026_grupo29.strategies import IAStrategy, crear_strategy


class Autor(Base):
    """Clase base abstracta para los autores de respuestas."""

    __tablename__ = "autores"

    id: Mapped[int] = mapped_column(primary_key=True)
    tipo: Mapped[str] = mapped_column(String(30))

    __mapper_args__ = {
        "polymorphic_on": tipo,
        "polymorphic_abstract": True,
    }
    
    respuestas: Mapped[list["Respuesta"]] = relationship(
        back_populates="autor",
    )

    @property
    def tipo_respuesta(self) -> str:
        raise NotImplementedError

    def crear_respuesta(
        self,
        texto: str,
        pregunta: "Pregunta",
    ) -> "Respuesta":
        raise NotImplementedError


class User(Autor):
    """Usuario que puede crear preguntas y responder."""

    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(
        ForeignKey("autores.id"),
        primary_key=True,
    )
    
    correo_electronico: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
    )
    
    contrasena: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    
    preguntas: Mapped[list["Pregunta"]] = relationship(
        back_populates="usuario",
    )
    
    votos: Mapped[list["Voto"]] = relationship(
        back_populates="usuario",
    )

    __mapper_args__ = {
        "polymorphic_identity": "usuario",
    }

    @property
    def tipo_respuesta(self) -> str:
        return "usuario"

    def crear_respuesta(
        self,
        texto: str,
        pregunta: "Pregunta",
    ) -> "Respuesta":
        return UserResponse(texto=texto, pregunta=pregunta, autor=self)

    def generar_pregunta(
        self,
        titulo: str,
        texto: str,
        categoria: "Categoria",
    ) -> Pregunta:
        return Pregunta(
            titulo=titulo,
            texto=texto,
            categoria=categoria,
            usuario=self,
        )

    def aceptar_respuesta(self, respuesta: "Respuesta") -> "Respuesta":
        respuesta.aceptada = True
        return respuesta

    def votar(self, respuesta: "Respuesta", valor: int) -> Voto:
        return Voto(usuario=self, respuesta=respuesta, valor=valor)


class Admin(User):
    """Usuario administrador."""

    __tablename__ = "administradores"

    id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id"),
        primary_key=True,
    )

    __mapper_args__ = {
        "polymorphic_identity": "admin",
    }

    def generar_tag(self, descripcion: str) -> Tag:
        return Tag(descripcion=descripcion)


class AgenteIA(Autor):
    """Agente de inteligencia artificial."""

    __tablename__ = "agentes_ia"

    id: Mapped[int] = mapped_column(
        ForeignKey("autores.id"),
        primary_key=True,
    )
    
    estrategia: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    __mapper_args__ = {
        "polymorphic_identity": "agente_ia",
    }

    @property
    def tipo_respuesta(self) -> str:
        return "agente_ia"

    def crear_respuesta(
        self,
        texto: str,
        pregunta: "Pregunta",
    ) -> "Respuesta":
        return AgenteIAResponse(texto=texto, pregunta=pregunta, autor=self)

    @classmethod
    def generar_agente(cls, strategy: IAStrategy) -> "AgenteIA":
        agente = cls(estrategia=strategy.nombre)
        agente.set_strategy(strategy)
        return agente

    def set_strategy(self, strategy: IAStrategy) -> None:
        self._strategy = strategy
        self.estrategia = strategy.nombre

    def obtener_strategy(self) -> IAStrategy:
        strategy = getattr(self, "_strategy", None)

        if strategy is None:
            strategy = crear_strategy(self.estrategia)
            self._strategy = strategy

        return strategy

    def generar_respuesta(self, pregunta: "Pregunta") -> str:
        return self.obtener_strategy().generar_respuesta(pregunta)
