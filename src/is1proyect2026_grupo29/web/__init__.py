from functools import wraps

from flask import abort, redirect, session, url_for

from is1proyect2026_grupo29.database import get_db_session
from is1proyect2026_grupo29.models import Admin, User


def usuario_actual():
    usuario_id = session.get("usuario_id")

    if usuario_id is None:
        return None

    return get_db_session().get(User, usuario_id)


def login_required(view):
    @wraps(view)
    def envuelta(*args, **kwargs):
        if session.get("usuario_id") is None:
            return redirect(url_for("auth.login"))

        return view(*args, **kwargs)

    return envuelta


def admin_required(view):
    @wraps(view)
    def envuelta(*args, **kwargs):
        if not isinstance(usuario_actual(), Admin):
            abort(403)

        return view(*args, **kwargs)

    return envuelta
