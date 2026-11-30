from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from sqlalchemy.exc import IntegrityError

from is1proyect2026_grupo29.database import get_db_session
from is1proyect2026_grupo29.models import Categoria, Pregunta, Tag
from is1proyect2026_grupo29.web import admin_required, login_required, usuario_actual

preguntas_web_bp = Blueprint(
    "web_preguntas",
    __name__,
    url_prefix="/web/preguntas",
)


def obtener_tags(db_session, ids):
    if not ids:
        return []

    seleccionados = db_session.query(Tag).filter(Tag.id.in_(ids)).all()

    if len(seleccionados) != len(set(ids)):
        return None

    return seleccionados


@preguntas_web_bp.get("/")
@login_required
def index():
    db_session = get_db_session()
    preguntas = (
        db_session.query(Pregunta)
        .order_by(Pregunta.id.desc())
        .all()
    )

    return render_template("preguntas/index.html", preguntas=preguntas)


@preguntas_web_bp.get("/<int:pregunta_id>")
@login_required
def detalle(pregunta_id):
    db_session = get_db_session()
    pregunta = db_session.get(Pregunta, pregunta_id)

    if pregunta is None:
        abort(404)

    return render_template(
        "preguntas/detalle.html",
        pregunta=pregunta,
        editando_pregunta=False,
        es_autor_pregunta=pregunta.usuario_id == usuario_actual().id,
        categorias=db_session.query(Categoria).order_by(
            Categoria.descripcion
        ).all(),
        tags=db_session.query(Tag).order_by(Tag.descripcion).all(),
    )


@preguntas_web_bp.get("/por-categoria/<int:categoria_id>")
@login_required
def por_categoria(categoria_id):
    db_session = get_db_session()
    categoria = db_session.get(Categoria, categoria_id)

    if categoria is None:
        abort(404)

    return render_template(
        "preguntas/filtradas.html",
        titulo=f"Categoría: {categoria.descripcion}",
        preguntas=categoria.preguntas,
    )


@preguntas_web_bp.get("/por-tag/<int:tag_id>")
@login_required
def por_tag(tag_id):
    db_session = get_db_session()
    tag = db_session.get(Tag, tag_id)

    if tag is None:
        abort(404)

    return render_template(
        "preguntas/filtradas.html",
        titulo=f"Tag: {tag.descripcion}",
        preguntas=tag.preguntas,
    )


@preguntas_web_bp.route("/nueva", methods=["GET", "POST"])
@login_required
def nueva():
    db_session = get_db_session()
    categorias = (
        db_session.query(Categoria)
        .order_by(Categoria.descripcion)
        .all()
    )
    tags = db_session.query(Tag).order_by(Tag.descripcion).all()

    if request.method == "POST":
        titulo = request.form.get("titulo", "").strip()
        texto = request.form.get("texto", "").strip()
        categoria_id = request.form.get("categoria_id", type=int)
        categoria = (
            db_session.get(Categoria, categoria_id)
            if categoria_id is not None
            else None
        )
        seleccionados = obtener_tags(
            db_session,
            request.form.getlist("tag_ids", type=int),
        )

        if not titulo or not texto or categoria is None or seleccionados is None:
            flash("Titulo, texto y categoria son obligatorios; revise los tags.")
            return render_template(
                "preguntas/form.html",
                pregunta=None,
                categorias=categorias,
                tags=tags,
            )

        pregunta = usuario_actual().generar_pregunta(
            titulo,
            texto,
            categoria,
        )
        pregunta.tags.extend(seleccionados)
        db_session.add(pregunta)
        db_session.commit()
        flash("Pregunta creada correctamente.")
        return redirect(url_for("web_preguntas.index"))

    return render_template(
        "preguntas/form.html",
        pregunta=None,
        categorias=categorias,
        tags=tags,
    )


@preguntas_web_bp.route("/<int:pregunta_id>/editar", methods=["GET", "POST"])
@login_required
def editar(pregunta_id):
    db_session = get_db_session()
    pregunta = db_session.get(Pregunta, pregunta_id)

    if pregunta is None:
        abort(404)

    if pregunta.usuario_id != usuario_actual().id:
        abort(403)

    categorias = (
        db_session.query(Categoria)
        .order_by(Categoria.descripcion)
        .all()
    )
    tags = db_session.query(Tag).order_by(Tag.descripcion).all()

    if request.method == "POST":
        titulo = request.form.get("titulo", "").strip()
        texto = request.form.get("texto", "").strip()
        categoria_id = request.form.get("categoria_id", type=int)
        categoria = (
            db_session.get(Categoria, categoria_id)
            if categoria_id is not None
            else None
        )
        seleccionados = obtener_tags(
            db_session,
            request.form.getlist("tag_ids", type=int),
        )

        if not titulo or not texto or categoria is None or seleccionados is None:
            flash("Titulo, texto y categoria son obligatorios; revise los tags.")
        else:
            pregunta.titulo = titulo
            pregunta.texto = texto
            pregunta.categoria = categoria
            pregunta.tags = seleccionados
            db_session.commit()
            flash("Pregunta actualizada correctamente.")
            return redirect(
                url_for("web_preguntas.detalle", pregunta_id=pregunta_id)
            )

    return render_template(
        "preguntas/detalle.html",
        pregunta=pregunta,
        editando_pregunta=True,
        es_autor_pregunta=True,
        categorias=categorias,
        tags=tags,
    )


@preguntas_web_bp.post("/<int:pregunta_id>/eliminar")
@login_required
@admin_required
def eliminar(pregunta_id):
    db_session = get_db_session()
    pregunta = db_session.get(Pregunta, pregunta_id)

    if pregunta is None:
        abort(404)

    try:
        db_session.delete(pregunta)
        db_session.commit()
        flash("Pregunta eliminada correctamente.")
    except IntegrityError:
        db_session.rollback()
        flash("No se puede eliminar una pregunta con respuestas.")

    return redirect(url_for("web_preguntas.index"))
