from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    request,
    url_for,
)
from sqlalchemy.exc import IntegrityError

from is1proyect2026_grupo29.database import get_db_session
from is1proyect2026_grupo29.models import Pregunta, Respuesta, Voto
from is1proyect2026_grupo29.web import admin_required, login_required, usuario_actual

respuestas_web_bp = Blueprint(
    "web_respuestas",
    __name__,
    url_prefix="/web/respuestas",
)


@respuestas_web_bp.post("/nueva")
@login_required
def nueva():
    db_session = get_db_session()
    texto = request.form.get("texto", "").strip()
    pregunta_id = request.form.get("pregunta_id", type=int)
    pregunta = (
        db_session.get(Pregunta, pregunta_id)
        if pregunta_id is not None
        else None
    )

    if pregunta is None:
        abort(404)

    if not texto:
        flash("El texto es obligatorio.")
    else:
        respuesta = usuario_actual().crear_respuesta(texto, pregunta)
        db_session.add(respuesta)
        db_session.commit()
        flash("Respuesta creada correctamente.")

    return redirect(url_for("web_preguntas.detalle", pregunta_id=pregunta.id))


@respuestas_web_bp.post("/<int:respuesta_id>/aceptar")
@login_required
def aceptar(respuesta_id):
    db_session = get_db_session()
    respuesta = db_session.get(Respuesta, respuesta_id)

    if respuesta is None:
        abort(404)

    if respuesta.pregunta.usuario_id != usuario_actual().id:
        abort(403)

    respuesta.aceptada = request.form.get("aceptada") == "1"
    db_session.commit()
    flash("Aceptación actualizada.")
    return redirect(
        url_for("web_preguntas.detalle", pregunta_id=respuesta.pregunta_id)
    )


@respuestas_web_bp.post("/<int:respuesta_id>/votar")
@login_required
def votar(respuesta_id):
    db_session = get_db_session()
    respuesta = db_session.get(Respuesta, respuesta_id)
    valor = request.form.get("valor", type=int)
    destino = (
        url_for("web_preguntas.detalle", pregunta_id=respuesta.pregunta_id)
        if respuesta is not None
        else url_for("web_preguntas.index")
    )

    if respuesta is None:
        abort(404)

    if valor not in (-1, 1):
        flash("El voto debe ser Sí o No.")
        return redirect(destino)

    existe = (
        db_session.query(Voto)
        .filter_by(usuario_id=usuario_actual().id, respuesta_id=respuesta_id)
        .first()
    )

    if existe is not None:
        existe.valor = valor
        db_session.commit()
        flash("Voto actualizado.")
        return redirect(destino)

    try:
        db_session.add(usuario_actual().votar(respuesta, valor))
        db_session.commit()
        flash("Voto registrado.")
    except IntegrityError:
        db_session.rollback()
        flash("Ya votaste esta respuesta.")

    return redirect(destino)


@respuestas_web_bp.post("/<int:respuesta_id>/eliminar")
@login_required
@admin_required
def eliminar(respuesta_id):
    db_session = get_db_session()
    respuesta = db_session.get(Respuesta, respuesta_id)

    if respuesta is None:
        abort(404)

    pregunta_id = respuesta.pregunta_id

    try:
        db_session.delete(respuesta)
        db_session.commit()
        flash("Respuesta eliminada correctamente.")
    except IntegrityError:
        db_session.rollback()
        flash("No se puede eliminar una respuesta con votos.")

    return redirect(url_for("web_preguntas.detalle", pregunta_id=pregunta_id))
