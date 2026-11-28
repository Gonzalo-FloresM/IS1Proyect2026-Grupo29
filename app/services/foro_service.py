from app.extensions import db
from app.models import User, Pregunta, Categoria, Tag, Respuesta
from app.patterns.factory import FabricaUser, FabricaAgIA, RespuestaFactory


class ForoService:
    @staticmethod
    def registrar_usuario(correo: str, contrasena: str, es_admin: bool = False) -> User:
        if User.query.filter_by(correo_electronico=correo).first():
            raise ValueError("El correo ya está registrado.")
        usuario = FabricaUser().crear_autor(correo, contrasena, es_admin=es_admin)
        db.session.add(usuario)
        db.session.commit()
        return usuario

    @staticmethod
    def autenticar_usuario(correo: str, contrasena: str) -> User | None:
        usuario = User.query.filter_by(correo_electronico=correo).first()
        if usuario and usuario.verificar_contrasena(contrasena):
            return usuario
        return None

    @staticmethod
    def crear_pregunta(usuario: User, titulo: str, texto: str, categoria_id: int, tag_ids: list) -> Pregunta:
        categoria = db.session.get(Categoria, categoria_id)
        tags = Tag.query.filter(Tag.id.in_(tag_ids)).all()
        if not categoria or len(tags) < 1:
            raise ValueError("Se requiere 1 categoría válida y al menos 1 tag.")
        pregunta = usuario.generar_pregunta(titulo, texto, categoria, tags)
        db.session.add(pregunta)
        db.session.commit()
        return pregunta

    @staticmethod
    def responder_como_usuario(usuario: User, pregunta_id: int, texto: str) -> Respuesta:
        pregunta = db.session.get(Pregunta, pregunta_id)
        resp = RespuestaFactory.crear_respuesta(autor=usuario, pregunta=pregunta, texto=texto)
        db.session.add(resp)
        db.session.commit()
        return resp

    @staticmethod
    def responder_como_ia(pregunta_id: int, proveedor: str) -> Respuesta:
        pregunta = db.session.get(Pregunta, pregunta_id)
        agente = FabricaAgIA().crear_autor(proveedor=proveedor)
        db.session.add(agente)
        resp_ia = RespuestaFactory.crear_respuesta(autor=agente, pregunta=pregunta)
        db.session.add(resp_ia)
        db.session.commit()
        return resp_ia