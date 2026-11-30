from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from is1proyect2026_grupo29.database import get_db_session
from is1proyect2026_grupo29.models import User

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        correo = request.form.get("correo", "").strip().lower()
        contrasena = request.form.get("contrasena", "")
        db_session = get_db_session()

        usuario = db_session.query(User).filter_by(
            correo_electronico=correo
        ).first()

        if usuario is not None and check_password_hash(
            usuario.contrasena, contrasena
        ):
            session.clear()
            session["usuario_id"] = usuario.id
            flash("Sesion iniciada correctamente.")
            return redirect(url_for("web_preguntas.index"))

        flash("Credenciales invalidas.")

    return render_template("auth/login.html")


@auth_bp.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "POST":
        correo = request.form.get("correo", "").strip().lower()
        contrasena = request.form.get("contrasena", "")
        db_session = get_db_session()

        if not correo or len(correo) > 255 or len(contrasena) < 8:
            flash("Correo invalido o contraseña menor a 8 caracteres.")
        else:
            existente = db_session.query(User).filter_by(
                correo_electronico=correo
            ).first()

            if existente is not None:
                flash("Ese correo ya esta registrado.")
            else:
                usuario = User(
                    correo_electronico=correo,
                    contrasena=generate_password_hash(contrasena),
                )

                try:
                    db_session.add(usuario)
                    db_session.commit()
                    session.clear()
                    session["usuario_id"] = usuario.id
                    flash("Cuenta creada. Sesion iniciada.")
                    return redirect(url_for("web_preguntas.index"))
                except IntegrityError:
                    db_session.rollback()
                    flash("Ese correo ya esta registrado.")

    return render_template("auth/registro.html")


@auth_bp.get("/logout")
def logout():
    session.clear()
    flash("Sesion cerrada.")
    return redirect(url_for("auth.login"))
