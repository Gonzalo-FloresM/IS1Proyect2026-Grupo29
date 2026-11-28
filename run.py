from app import create_app
from app.extensions import db
from app.models import Autor
from app.patterns.factory import FabricaUser, FabricaAgIA, RespuestaFactory
from app.patterns.strategy import GeminiStrategy

app = create_app()


def seed_data():
    """Carga datos iniciales de prueba si la base de datos está vacía."""
    if Autor.query.first():
        return

    fabrica_user = FabricaUser()
    fabrica_ia = FabricaAgIA()

    admin = fabrica_user.crear_autor("admin@foro.com", "admin123", es_admin=True)
    alumno = fabrica_user.crear_autor("camila@unrc.edu.ar", "pass123", es_admin=False)
    agente = fabrica_ia.crear_autor(proveedor="openai")

    db.session.add_all([admin, alumno, agente])
    db.session.commit()

    cat = admin.generar_categoria("Ingeniería de Software")
    tag1 = admin.generar_tag("Patrones de Diseño")
    tag2 = admin.generar_tag("Python")
    db.session.add_all([cat, tag1, tag2])
    db.session.commit()

    preg = alumno.generar_pregunta(
        titulo="¿Cuándo usar Strategy vs Factory?",
        texto="Necesito desacoplar algoritmos y creación de objetos en Flask.",
        categoria=cat,
        tags=[tag1, tag2],
    )
    db.session.add(preg)
    db.session.commit()

    r1 = RespuestaFactory.crear_respuesta(agente, preg)
    agente.strategy = GeminiStrategy()
    r2 = RespuestaFactory.crear_respuesta(agente, preg)
    r3 = RespuestaFactory.crear_respuesta(alumno, preg, "¡Gracias por las respuestas!")

    db.session.add_all([r1, r2, r3])
    db.session.commit()


if __name__ == "_main_":
    with app.app_context():
        seed_data()
    app.run(debug=True)