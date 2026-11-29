from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


class Database:
    def init_app(self, app):
        database_url = app.config.get("DATABASE_URL")

        if not database_url:
            raise RuntimeError(
                "No se configuró la variable DATABASE_URL"
            )

        engine = create_engine(
            database_url,
            echo=app.config["DB_ECHO"],
            pool_pre_ping=app.config["DB_POOL_PRE_PING"],
        )

        session_factory = sessionmaker(
            bind=engine,
            autoflush=False,
            autocommit=False,
        )

        app.extensions["database_engine"] = engine
        app.extensions["database_session_factory"] = session_factory


db = Database()
