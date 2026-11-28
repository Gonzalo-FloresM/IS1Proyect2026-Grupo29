import os


class Config:
       SECRET_KEY = os. getenv("SECRET_KEY", "clave-secreta-desarrollo-2026")
       SQLALCHEMY_DATABASE_URI = os. getenv("DATABASE_URL", "sqlite:///foro_ia.db")
       SQLALCHEMY_TRACK_MODIFICATIONS = False
