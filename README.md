# IS1Proyect2026-Grupo29

Plataforma colaborativa de preguntas y respuestas con agentes de IA, desarrollada para el taller de Ingeniería de Software 1 (UNRC, 2026).

## Requisitos

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)

## Instalación

```bash
uv sync --locked
cp .env.example .env
```

## Configuración

| Variable | Descripción | Valor por defecto |
| --- | --- | --- |
| `APP_ENV` | `development`, `testing` o `production` | `development` |
| `PORT` | Puerto del servidor | `5000` |
| `SECRET_KEY` | Clave secreta de Flask | `dev-only-change-me` |
| `DATABASE_URL` | URL de SQLAlchemy | `sqlite:///is1proyect.db` |
| `TEST_DATABASE_URL` | Base de los tests | `sqlite:///:memory:` |

La configuración se centraliza en `src/is1proyect2026_grupo29/config.py`; las extensiones se inicializan en `extensions.py` y se accede a la sesión mediante `get_db_session()`.

## Ejecución

```bash
uv run python run.py
# o
uv run is1proyect2026-grupo29
```

Health checks: `GET /health` y `GET /health/db`.

## Base de datos

```bash
uv run alembic upgrade head
uv run alembic revision --autogenerate -m "descripcion"
```

En desarrollo se puede usar SQLite; en producción se recomienda PostgreSQL (`psycopg[binary]` ya está incluido).

## Tests y lint

```bash
uv run pytest
uv run ruff check .
```

La misma verificación corre en GitHub Actions (`.github/workflows/ci.yml`).

## API

Recursos REST bajo `/categorias`, `/tags`, `/usuarios`, `/preguntas`, `/respuestas` y `/votos`, con operaciones GET/POST/PUT/DELETE. Las preguntas también exponen `/preguntas/<id>/tags` para asociar y desasociar tags.

## Interfaz web

La interfase HTML usa Jinja2 y `static/css/app.css`. Registrate con `GET /registro` o ingresá con `GET /login` (usuario creado por la API o por el registro, con su contraseña). En `/web/preguntas/` cada título abre `/web/preguntas/<id>`: ese template muestra el autor, los tags y todas las respuestas, permite responder y votar con Sí/No (el voto se puede cambiar); las respuestas no se editan. Solo el autor de la pregunta puede editarla y aceptar/desaceptar respuestas; solo los administradores ven las opciones de eliminar. Al seleccionar una categoría o un tag se abre `/web/preguntas/por-categoria/<id>` o `/web/preguntas/por-tag/<id>` con las preguntas relacionadas. El alta de preguntas elige uno o varios tags existentes y el autor siempre es quien las formuló. No hay template de usuarios; la API REST sigue en `/usuarios/<id>` (alta en `POST /usuarios/`).

Para crear un administrador, primero registrá el usuario y después ejecutá `uv run flask --app is1proyect2026_grupo29 crear-admin admin@ejemplo.com`. Solo ese rol ve el link "Administración" y puede usar `/admin/tags/` y `/admin/categorias/`; un usuario común recibe 403.

## Patrones de diseño

- **Strategy**: `IAStrategy` define `generar_respuesta(pregunta)` y las implementaciones `OpenAIStrategy`, `GeminiStrategy` y `LocalModelStrategy` son intercambiables. `AgenteIA` delega en la estrategia configurada (`set_strategy`, `obtener_strategy`, `generar_respuesta`) sin conocer al proveedor. `crear_strategy(nombre)` construye la implementación correspondiente.
- **Factory Method**: `Autor.crear_respuesta()` es el método factory; `User` y `AgenteIA` deciden si el producto es `UserResponse` o `AgenteIAResponse`. `Respuesta.crear()` permite crear respuestas sin que el llamador distinga el autor.

La lógica de dominio también vive en los modelos: `User.generar_pregunta`, `User.aceptar_respuesta`, `User.votar`, `Admin.generar_tag` y `Respuesta.calcular_puntuacion`.
