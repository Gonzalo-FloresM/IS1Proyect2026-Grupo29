from datetime import datetime
from app.extensions import db

pregunta_tags = db.Table(
    "pregunta_tags",
    db.Column("pregunta_id", db.Integer, db.ForeignKey("pregunta.id"), primary_key=True),
    db.Column("tag_id", db.Integer, db.ForeignKey("tag.id"), primary_key=True),
)


class Categoria(db.Model):
    _tablename_ = "categoria"
    id = db.Column(db.Integer, primary_key=True)
    descripcion = db.Column(db.String(100), unique=True, nullable=False)
    preguntas = db.relationship("Pregunta", back_populates="categoria", lazy=True)


class Tag(db.Model):
    _tablename_ = "tag"
    id = db.Column(db.Integer, primary_key=True)
    descripcion = db.Column(db.String(50), unique=True, nullable=False)


class Pregunta(db.Model):
    _tablename_ = "pregunta"
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    texto = db.Column(db.Text, nullable=False)
    fecha = db.Column(db.Integer, default=lambda: int(datetime.utcnow().timestamp()), nullable=False)

    autor_id = db.Column(db.Integer, db.ForeignKey("autor.id"), nullable=False)
    autor = db.relationship("Autor", back_populates="preguntas")

    categoria_id = db.Column(db.Integer, db.ForeignKey("categoria.id"), nullable=False)
    categoria = db.relationship("Categoria", back_populates="preguntas")

    tags = db.relationship("Tag", secondary=pregunta_tags, lazy="subquery")
    respuestas = db.relationship("Respuesta", back_populates="pregunta", lazy=True)


class Respuesta(db.Model):
    _tablename_ = "respuesta"
    id = db.Column(db.Integer, primary_key=True)
    texto = db.Column(db.Text, nullable=False)
    aceptada = db.Column(db.Boolean, default=False, nullable=False)
    puntuacion = db.Column(db.Integer, default=0, nullable=False)
    tipo_respuesta = db.Column(db.String(50), nullable=False)

    autor_id = db.Column(db.Integer, db.ForeignKey("autor.id"), nullable=False)
    autor = db.relationship("Autor", back_populates="respuestas")

    pregunta_id = db.Column(db.Integer, db.ForeignKey("pregunta.id"), nullable=False)
    pregunta = db.relationship("Pregunta", back_populates="respuestas")

    _mapper_args_ = {
        "polymorphic_identity": "respuesta",
        "polymorphic_on": tipo_respuesta,
    }

    def calcular_puntuacion(self) -> int:
        return self.puntuacion + (10 if self.aceptada else 0)


class UserResponse(Respuesta):
    _tablename_ = "user_response"
    id = db.Column(db.Integer, db.ForeignKey("respuesta.id"), primary_key=True)
    _mapper_args_ = {"polymorphic_identity": "user_response"}


class AgenteIAResponse(Respuesta):
    _tablename_ = "agente_ia_response"
    id = db.Column(db.Integer, db.ForeignKey("respuesta.id"), primary_key=True)
    _mapper_args_ = {"polymorphic_identity": "agente_ia_response"}