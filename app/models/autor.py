from werkzeug.security import generate_password_hash, check_password_hash
from app.extensions import db
from app.patterns.strategy import IAStrategy, OpenAIStrategy, GeminiStrategy, LocalModelStrategy


class Autor(db.Model):
    __tablename__ = "autor"

    id = db.Column(db.Integer, primary_key=True)
    tipo_autor = db.Column(db.String(50), nullable=False)

    preguntas = db.relationship("Pregunta", back_populates="autor", lazy=True)
    respuestas = db.relationship("Respuesta", back_populates="autor", lazy=True)

    __mapper_args__ = {
        "polymorphic_identity": "autor",
        "polymorphic_on": tipo_autor,
    }

    def generar_respuesta(self, pregunta, texto: str = None):
        raise NotImplementedError("Las subclases deben implementar generar_respuesta()")


class User(Autor):
    __tablename__ = "user"

    id = db.Column(db.Integer, db.ForeignKey("autor.id"), primary_key=True)
    correo_electronico = db.Column(db.String(120), unique=True, nullable=False)
    contrasena_hash = db.Column(db.String(256), nullable=False)

    __mapper_args__ = {"polymorphic_identity": "user"}

    def __init__(self, correo_electronico: str, contrasena: str):
        self.correo_electronico = correo_electronico
        self.set_contrasena(contrasena)

    def set_contrasena(self, contrasena: str):
        self.contrasena_hash = generate_password_hash(contrasena)

    def verificar_contrasena(self, contrasena: str) -> bool:
        return check_password_hash(self.contrasena_hash, contrasena)

    def es_admin(self) -> bool:
        return False

    def generar_pregunta(self, titulo: str, texto: str, categoria, tags: list):
        from app.models.foro import Pregunta
        if not tags or len(tags) < 1:
            raise ValueError("Una pregunta debe tener al menos una etiqueta (Tag) [1..*].")
        return Pregunta(titulo=titulo, texto=texto, autor=self, categoria=categoria, tags=tags)

    def generar_respuesta(self, pregunta, texto: str = None):
        from app.models.foro import UserResponse
        if not texto:
            raise ValueError("El usuario debe proveer el texto de la respuesta.")
        return UserResponse(texto=texto, autor=self, pregunta=pregunta)

    def aceptar_respuesta(self, respuesta):
        if respuesta.pregunta.autor_id != self.id:
            raise PermissionError("Solo el autor de la pregunta puede aceptar una respuesta.")
        respuesta.aceptada = True

    def votar(self, respuesta, delta: int = 1):
        respuesta.puntuacion += delta
        respuesta.calcular_puntuacion()


class Usuario(User):
    __tablename__ = "usuario"
    id = db.Column(db.Integer, db.ForeignKey("user.id"), primary_key=True)
    __mapper_args__ = {"polymorphic_identity": "usuario"}


class Admin(User):
    __tablename__ = "admin"
    id = db.Column(db.Integer, db.ForeignKey("user.id"), primary_key=True)
    __mapper_args__ = {"polymorphic_identity": "admin"}

    def es_admin(self) -> bool:
        return True

    def generar_tag(self, descripcion: str):
        from app.models.foro import Tag
        return Tag(descripcion=descripcion)

    def generar_categoria(self, descripcion: str):
        from app.models.foro import Categoria
        return Categoria(descripcion=descripcion)


class AgenteIA(Autor):
    __tablename__ = "agente_ia"

    id = db.Column(db.Integer, db.ForeignKey("autor.id"), primary_key=True)
    nombre_estrategia = db.Column(db.String(50), nullable=False)

    __mapper_args__ = {"polymorphic_identity": "agente_ia"}

    def __init__(self, strategy: IAStrategy):
        self._strategy = strategy
        self.nombre_estrategia = strategy.__class__.__name__

    @property
    def strategy(self) -> IAStrategy:
        if not hasattr(self, "_strategy") or self._strategy is None:
            mapa = {
                "OpenAIStrategy": OpenAIStrategy,
                "GeminiStrategy": GeminiStrategy,
                "LocalModelStrategy": LocalModelStrategy,
            }
            self._strategy = mapa.get(self.nombre_estrategia, OpenAIStrategy)()
        return self._strategy

    @strategy.setter
    def strategy(self, nueva_estrategia: IAStrategy):
        self._strategy = nueva_estrategia
        self.nombre_estrategia = nueva_estrategia.__class__.__name__

    def generar_respuesta(self, pregunta, texto: str = None):
        from app.models.foro import AgenteIAResponse
        prompt = f"{pregunta.titulo}: {pregunta.texto}"
        contenido_generado = self.strategy.generar_contenido(prompt)
        return AgenteIAResponse(texto=contenido_generado, autor=self, pregunta=pregunta)