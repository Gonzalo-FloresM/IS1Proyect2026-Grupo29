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
from is1proyect2026_grupo29.models import Categoria, Tag
from is1proyect2026_grupo29.web import admin_required, login_required, usuario_actual

admin_bp = Blueprint(
    "admin",
    __name__,
    url_prefix="/admin",
)


@admin_bp.get("/")
@login_required
@admin_required
def index():
    return render_template("admin/index.html")


@admin_bp.get("/tags/")
@login_required
@admin_required
def tags():
    db_session = get_db_session()
    tags = db_session.query(Tag).order_by(Tag.descripcion).all()

    return render_template("admin/tags/index.html", tags=tags)


@admin_bp.route("/tags/nueva", methods=["GET", "POST"])
@login_required
@admin_required
def tag_nueva():
    db_session = get_db_session()

    if request.method == "POST":
        descripcion = request.form.get("descripcion", "").strip().lower()

        if not descripcion:
            flash("La descripcion es obligatoria.")
        else:
            tag = usuario_actual().generar_tag(descripcion)

            try:
                db_session.add(tag)
                db_session.commit()
                flash("Tag creado correctamente.")
                return redirect(url_for("admin.tags"))
            except IntegrityError:
                db_session.rollback()
                flash("Ya existe un tag con esa descripcion.")

    return render_template(
        "admin/form.html",
        titulo="Nuevo tag",
        entidad="tag",
        valor="",
        action=url_for("admin.tag_nueva"),
    )


@admin_bp.route("/tags/<int:tag_id>/editar", methods=["GET", "POST"])
@login_required
@admin_required
def tag_editar(tag_id):
    db_session = get_db_session()
    tag = db_session.get(Tag, tag_id)

    if tag is None:
        abort(404)

    if request.method == "POST":
        descripcion = request.form.get("descripcion", "").strip().lower()

        if not descripcion:
            flash("La descripcion es obligatoria.")
        else:
            tag.descripcion = descripcion

            try:
                db_session.commit()
                flash("Tag actualizado correctamente.")
                return redirect(url_for("admin.tags"))
            except IntegrityError:
                db_session.rollback()
                flash("Ya existe un tag con esa descripcion.")

    return render_template(
        "admin/form.html",
        titulo="Editar tag",
        entidad="tag",
        valor=tag.descripcion,
        action=url_for("admin.tag_editar", tag_id=tag_id),
    )


@admin_bp.post("/tags/<int:tag_id>/eliminar")
@login_required
@admin_required
def tag_eliminar(tag_id):
    db_session = get_db_session()
    tag = db_session.get(Tag, tag_id)

    if tag is None:
        abort(404)

    try:
        db_session.delete(tag)
        db_session.commit()
        flash("Tag eliminado correctamente.")
    except IntegrityError:
        db_session.rollback()
        flash("No se puede eliminar un tag con preguntas asociadas.")

    return redirect(url_for("admin.tags"))


@admin_bp.get("/categorias/")
@login_required
@admin_required
def categorias():
    db_session = get_db_session()
    categorias = db_session.query(Categoria).order_by(Categoria.descripcion).all()

    return render_template(
        "admin/categorias/index.html",
        categorias=categorias,
    )


@admin_bp.route("/categorias/nueva", methods=["GET", "POST"])
@login_required
@admin_required
def categoria_nueva():
    db_session = get_db_session()

    if request.method == "POST":
        descripcion = request.form.get("descripcion", "").strip()

        if not descripcion:
            flash("La descripcion es obligatoria.")
        else:
            categoria = Categoria(descripcion=descripcion)

            try:
                db_session.add(categoria)
                db_session.commit()
                flash("Categoria creada correctamente.")
                return redirect(url_for("admin.categorias"))
            except IntegrityError:
                db_session.rollback()
                flash("Ya existe una categoria con esa descripcion.")

    return render_template(
        "admin/form.html",
        titulo="Nueva categoria",
        entidad="categoria",
        valor="",
        action=url_for("admin.categoria_nueva"),
    )


@admin_bp.route("/categorias/<int:categoria_id>/editar", methods=["GET", "POST"])
@login_required
@admin_required
def categoria_editar(categoria_id):
    db_session = get_db_session()
    categoria = db_session.get(Categoria, categoria_id)

    if categoria is None:
        abort(404)

    if request.method == "POST":
        descripcion = request.form.get("descripcion", "").strip()

        if not descripcion:
            flash("La descripcion es obligatoria.")
        else:
            categoria.descripcion = descripcion

            try:
                db_session.commit()
                flash("Categoria actualizada correctamente.")
                return redirect(url_for("admin.categorias"))
            except IntegrityError:
                db_session.rollback()
                flash("Ya existe una categoria con esa descripcion.")

    return render_template(
        "admin/form.html",
        titulo="Editar categoria",
        entidad="categoria",
        valor=categoria.descripcion,
        action=url_for("admin.categoria_editar", categoria_id=categoria_id),
    )


@admin_bp.post("/categorias/<int:categoria_id>/eliminar")
@login_required
@admin_required
def categoria_eliminar(categoria_id):
    db_session = get_db_session()
    categoria = db_session.get(Categoria, categoria_id)

    if categoria is None:
        abort(404)

    try:
        db_session.delete(categoria)
        db_session.commit()
        flash("Categoria eliminada correctamente.")
    except IntegrityError:
        db_session.rollback()
        flash("No se puede eliminar una categoria con preguntas asociadas.")

    return redirect(url_for("admin.categorias"))
