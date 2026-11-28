from flask import Blueprint, request, session, redirect, url_for, render_template_string, flash
from app.extensions import db
from app.models import User, Pregunta, Categoria, Tag, Respuesta
from app.services.foro_service import ForoService

foro_bp = Blueprint("foro", __name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Foro Q&A + Agentes IA</title>
    <style>
        :root { --bg:#0f172a; --surface:#1e293b; --surface-2:#334155; --primary:#3b82f6; --accent:#8b5cf6; --success:#10b981; --warning:#f59e0b; --danger:#ef4444; --text:#f8fafc; --muted:#94a3b8; --border:#334155; }
        * { box-sizing: border-box; font-family: 'Segoe UI', system-ui, sans-serif; }
        body { background: var(--bg); color: var(--text); margin: 0; }
        header { background: var(--surface); border-bottom: 1px solid var(--border); padding: 1rem 2rem; display: flex; justify-content: space-between; align-items: center; }
        header h1 { margin: 0; font-size: 1.2rem; }
        .badge { padding: 0.2rem 0.55rem; border-radius: 999px; font-size: 0.75rem; font-weight: 600; }
        .badge-admin { background: rgba(245,158,11,.2); color: #fbbf24; border: 1px solid #f59e0b; }
        .badge-user { background: rgba(59,130,246,.2); color: #60a5fa; border: 1px solid #3b82f6; }
        .badge-ia { background: rgba(139,92,246,.2); color: #c4b5fd; border: 1px solid #8b5cf6; }
        .badge-cat { background: #0284c7; color: #fff; }
        .badge-tag { background: var(--surface-2); color: var(--muted); }
        .badge-ok { background: rgba(16,185,129,.2); color: #34d399; border: 1px solid #10b981; }
        .container { max-width: 1150px; margin: 1.5rem auto; padding: 0 1rem; display: grid; grid-template-columns: 320px 1fr; gap: 1.5rem; }
        .card { background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 1.2rem; margin-bottom: 1.2rem; }
        input, textarea, select { width: 100%; padding: 0.5rem; margin: 0.3rem 0 0.8rem; border-radius: 6px; border: 1px solid var(--border); background: #0f172a; color: var(--text); }
        button { background: var(--primary); color: #fff; border: none; padding: 0.5rem 0.9rem; border-radius: 6px; cursor: pointer; font-weight: 600; }
        .btn-ia { background: var(--accent); } .btn-success { background: var(--success); } .btn-danger { background: var(--danger); } .btn-sm { padding: 0.25rem 0.55rem; font-size: 0.78rem; }
        .flash { max-width: 1150px; margin: 1rem auto 0; padding: 0.7rem 1rem; border-radius: 8px; background: rgba(59,130,246,.2); border: 1px solid var(--primary); color: #93c5fd; }
        .respuesta { background: #0f172a; border-left: 3px solid var(--primary); padding: 0.8rem; border-radius: 6px; margin-top: 0.7rem; }
        .respuesta.ia { border-left-color: var(--accent); } .respuesta.aceptada { border: 1px solid var(--success); }
        .inline-form { display: flex; gap: 0.5rem; margin-top: 0.7rem; } .inline-form input, .inline-form select { margin: 0; }
    </style>
</head>
<body>
<header>
    <h1>Foro Q&amp;A &bull; Strategy &amp; Abstract Factory</h1>
    <div>
        {% if usuario_actual %}
            {{ usuario_actual.correo_electronico }}
            <span class="badge {{ 'badge-admin' if usuario_actual.es_admin() else 'badge-user' }}">{{ 'Admin' if usuario_actual.es_admin() else 'Usuario' }}</span>
            <a href="{{ url_for('auth.logout') }}"><button class="btn-danger btn-sm">Salir</button></a>
        {% else %}
            <span style="color:var(--muted);">Invitado</span>
        {% endif %}
    </div>
</header>
{% for msg in get_flashed_messages() %}<div class="flash">{{ msg }}</div>{% endfor %}
<div class="container">
    <aside>
        {% if not usuario_actual %}
        <div class="card">
            <h3>Iniciar Sesión</h3>
            <form method="POST" action="{{ url_for('auth.login') }}">
                <input type="email" name="correo_electronico" placeholder="camila@unrc.edu.ar" required>
                <input type="password" name="contrasena" placeholder="Contraseña" required>
                <button type="submit" style="width:100%;">Ingresar</button>
            </form>
            <small style="color:var(--muted);">Admin: admin@foro.com / admin123<br>User: camila@unrc.edu.ar / pass123</small>
        </div>
        <div class="card">
            <h3>Registrarse</h3>
            <form method="POST" action="{{ url_for('auth.register') }}">
                <input type="email" name="correo_electronico" placeholder="Correo" required>
                <input type="password" name="contrasena" placeholder="Contraseña" required>
                <label><input type="checkbox" name="es_admin" value="1" style="width:auto;"> Es Administrador</label><br><br>
                <button type="submit" style="width:100%;background:var(--surface-2);">Crear cuenta</button>
            </form>
        </div>
        {% else %}
            {% if usuario_actual.es_admin() %}
            <div class="card" style="border-color:var(--warning);">
                <h3>Panel Admin</h3>
                <form method="POST" action="{{ url_for('foro.crear_categoria') }}">
                    <input type="text" name="descripcion" placeholder="Nueva Categoría" required>
                    <button type="submit" style="width:100%;background:var(--warning);color:#000;">+ Categoría</button>
                </form><br>
                <form method="POST" action="{{ url_for('foro.crear_tag') }}">
                    <input type="text" name="descripcion" placeholder="Nuevo Tag" required>
                    <button type="submit" style="width:100%;background:var(--warning);color:#000;">+ Tag</button>
                </form>
            </div>
            {% endif %}
            <div class="card">
                <h3>Nueva Pregunta</h3>
                <form method="POST" action="{{ url_for('foro.crear_pregunta') }}">
                    <input type="text" name="titulo" placeholder="Título" required>
                    <textarea name="texto" rows="3" placeholder="Detalle..." required></textarea>
                    <select name="categoria_id">{% for c in categorias %}<option value="{{ c.id }}">{{ c.descripcion }}</option>{% endfor %}</select>
                    {% for t in tags %}<label style="margin-right:8px;"><input type="checkbox" name="tag_ids" value="{{ t.id }}" style="width:auto;"> {{ t.descripcion }}</label>{% endfor %}<br><br>
                    <button type="submit" style="width:100%;">Publicar</button>
                </form>
            </div>
        {% endif %}
    </aside>
    <main>
        {% for p in preguntas %}
        <div class="card">
            <span class="badge badge-cat">{{ p.categoria.descripcion }}</span>
            <h2>{{ p.titulo }}</h2>
            <p>{{ p.texto }}</p>
            {% for t in p.tags %}<span class="badge badge-tag">#{{ t.descripcion }}</span> {% endfor %}
            <form class="inline-form" method="POST" action="{{ url_for('foro.responder_ia', pregunta_id=p.id) }}">
                <select name="proveedor" style="max-width:220px;">
                    <option value="openai">OpenAIStrategy</option>
                    <option value="gemini">GeminiStrategy</option>
                    <option value="local">LocalModelStrategy</option>
                </select>
                <button type="submit" class="btn-ia">Responder con IA</button>
            </form>
            {% for r in p.respuestas %}
            <div class="respuesta {{ 'ia' if r.tipo_respuesta == 'agente_ia_response' else '' }} {{ 'aceptada' if r.aceptada else '' }}">
                <div style="display:flex;justify-content:space-between;font-size:.82rem;color:var(--muted);">
                    <span>
                        {% if r.tipo_respuesta == 'agente_ia_response' %}<span class="badge badge-ia">AgenteIA ({{ r.autor.nombre_estrategia }})</span>
                        {% else %}<span class="badge badge-user">{{ r.autor.correo_electronico }}</span>{% endif %}
                        {% if r.aceptada %}<span class="badge badge-ok">Aceptada</span>{% endif %}
                    </span>
                    <span>
                        Pts: <strong>{{ r.calcular_puntuacion() }}</strong>
                        {% if usuario_actual %}
                        <form method="POST" action="{{ url_for('foro.votar', respuesta_id=r.id) }}" style="display:inline;"><button class="btn-sm">+1</button></form>
                        {% if usuario_actual.id == p.autor_id and not r.aceptada %}
                        <form method="POST" action="{{ url_for('foro.aceptar', respuesta_id=r.id) }}" style="display:inline;"><button class="btn-sm btn-success">Aceptar</button></form>
                        {% endif %}{% endif %}
                    </span>
                </div>
                <p style="margin:.4rem 0 0;">{{ r.texto }}</p>
            </div>
            {% endfor %}
            {% if usuario_actual %}
            <form class="inline-form" method="POST" action="{{ url_for('foro.responder', pregunta_id=p.id) }}">
                <input type="text" name="texto" placeholder="Escribe tu respuesta..." required>
                <button type="submit">Responder</button>
            </form>
            {% endif %}
        </div>
        {% endfor %}
    </main>
</div>
</body>
</html>
"""


@foro_bp.route("/")
def index():
    user_id = session.get("user_id")
    usuario_actual = db.session.get(User, user_id) if user_id else None
    return render_template_string(
        HTML_TEMPLATE,
        usuario_actual=usuario_actual,
        preguntas=Pregunta.query.order_by(Pregunta.id.desc()).all(),
        categorias=Categoria.query.all(),
        tags=Tag.query.all(),
    )


@foro_bp.route("/admin/categorias", methods=["POST"])
def crear_categoria():
    usuario = db.session.get(User, session.get("user_id"))
    if usuario and usuario.es_admin():
        desc = request.form.get("descripcion", "").strip()
        if desc and not Categoria.query.filter_by(descripcion=desc).first():
            db.session.add(usuario.generar_categoria(desc))
            db.session.commit()
    return redirect(url_for("foro.index"))


@foro_bp.route("/admin/tags", methods=["POST"])
def crear_tag():
    usuario = db.session.get(User, session.get("user_id"))
    if usuario and usuario.es_admin():
        desc = request.form.get("descripcion", "").strip()
        if desc and not Tag.query.filter_by(descripcion=desc).first():
            db.session.add(usuario.generar_tag(desc))
            db.session.commit()
    return redirect(url_for("foro.index"))


@foro_bp.route("/preguntas", methods=["POST"])
def crear_pregunta():
    usuario = db.session.get(User, session.get("user_id"))
    if usuario:
        try:
            ForoService.crear_pregunta(
                usuario=usuario,
                titulo=request.form.get("titulo"),
                texto=request.form.get("texto"),
                categoria_id=request.form.get("categoria_id"),
                tag_ids=request.form.getlist("tag_ids"),
            )
            flash("Pregunta publicada.")
        except ValueError as e:
            flash(str(e))
    return redirect(url_for("foro.index"))


@foro_bp.route("/preguntas/<int:pregunta_id>/responder", methods=["POST"])
def responder(pregunta_id):
    usuario = db.session.get(User, session.get("user_id"))
    if usuario:
        ForoService.responder_como_usuario(usuario, pregunta_id, request.form.get("texto"))
    return redirect(url_for("foro.index"))


@foro_bp.route("/preguntas/<int:pregunta_id>/responder-ia", methods=["POST"])
def responder_ia(pregunta_id):
    ForoService.responder_como_ia(pregunta_id, request.form.get("proveedor", "openai"))
    return redirect(url_for("foro.index"))


@foro_bp.route("/respuestas/<int:respuesta_id>/votar", methods=["POST"])
def votar(respuesta_id):
    usuario = db.session.get(User, session.get("user_id"))
    resp = db.session.get(Respuesta, respuesta_id)
    if usuario and resp:
        usuario.votar(resp, 1)
        db.session.commit()
    return redirect(url_for("foro.index"))


@foro_bp.route("/respuestas/<int:respuesta_id>/aceptar", methods=["POST"])
def aceptar(respuesta_id):
    usuario = db.session.get(User, session.get("user_id"))
    resp = db.session.get(Respuesta, respuesta_id)
    if usuario and resp:
        try:
            usuario.aceptar_respuesta(resp)
            db.session.commit()
        except PermissionError as e:
            flash(str(e))
    return redirect(url_for("foro.index"))