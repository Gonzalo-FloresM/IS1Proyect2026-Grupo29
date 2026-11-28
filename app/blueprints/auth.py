from flask import Blueprint, request, session, redirect, url_for, flash
from app.services.foro_service import ForoService

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST"])
def register():
    try:
        usuario = ForoService.registrar_usuario(
            correo=request.form.get("correo_electronico"),
            contrasena=request.form.get("contrasena"),
            es_admin=bool(request.form.get("es_admin")),
        )
        session["user_id"] = usuario.id
        flash(f"Cuenta creada ({'Admin' if usuario.es_admin() else 'Usuario'}).")
    except ValueError as e:
        flash(str(e))
    return redirect(url_for("foro.index"))


@auth_bp.route("/login", methods=["POST"])
def login():
    usuario = ForoService.autenticar_usuario(
        correo=request.form.get("correo_electronico"),
        contrasena=request.form.get("contrasena"),
    )
    if not usuario:
        flash("Credenciales inválidas.")
        return redirect(url_for("foro.index"))

    session["user_id"] = usuario.id
    flash(f"Bienvenido/a {usuario.correo_electronico} ({'Admin' if usuario.es_admin() else 'Usuario'}).")
    return redirect(url_for("foro.index"))


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("Sesión cerrada.")
    return redirect(url_for("foro.index"))