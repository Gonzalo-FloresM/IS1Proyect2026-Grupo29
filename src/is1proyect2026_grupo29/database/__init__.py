from flask import current_app, g


def get_db_session():
    """
    Obtiene la sesión de base de datos asociada
    a la petición actual de Flask.
    """
    if "db_session" not in g:
        session_factory = current_app.extensions["database_session_factory"]
        g.db_session = session_factory()

    return g.db_session
