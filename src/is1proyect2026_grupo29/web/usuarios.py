from flask import Blueprint, render_template

from is1proyect2026_grupo29.database import get_db_session
from is1proyect2026_grupo29.models import User

web_bp = Blueprint(
    "web",
    __name__,
    url_prefix="/users",
)


@web_bp.get("/")
def index():
    session = get_db_session()
    usuarios = session.query(User).order_by(User.id).all()

    return render_template("users/index.html", usuarios=usuarios)
