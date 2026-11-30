def test_login_requerido_invalido_y_logout(client, crear_usuario):
    usuario = crear_usuario("web@example.com")

    assert client.get("/web/preguntas/").status_code == 302

    invalido = client.post(
        "/login",
        data={
            "correo": usuario["correo_electronico"],
            "contrasena": "incorrecta",
        },
        follow_redirects=True,
    )
    assert b"Credenciales invalidas" in invalido.data

    valido = client.post(
        "/login",
        data={
            "correo": usuario["correo_electronico"],
            "contrasena": "password123",
        },
    )
    assert valido.status_code == 302
    assert client.get("/web/preguntas/").status_code == 200

    client.get("/logout")
    assert client.get("/web/preguntas/").status_code == 302


def test_abm_preguntas(client, crear_usuario, crear_categoria, crear_admin):
    usuario = crear_usuario("web@example.com")
    categoria = crear_categoria("Python")
    client.post(
        "/login",
        data={
            "correo": usuario["correo_electronico"],
            "contrasena": "password123",
        },
    )

    creada = client.post(
        "/web/preguntas/nueva",
        data={
            "titulo": "Titulo web",
            "texto": "Texto web",
            "categoria_id": categoria["id"],
        },
        follow_redirects=True,
    )
    assert b"Titulo web" in creada.data

    pregunta = next(
        pregunta
        for pregunta in client.get("/preguntas/").get_json()
        if pregunta["titulo"] == "Titulo web"
    )

    editada = client.post(
        f"/web/preguntas/{pregunta['id']}/editar",
        data={
            "titulo": "Titulo editado",
            "texto": "Texto editado",
            "categoria_id": categoria["id"],
        },
        follow_redirects=True,
    )
    assert b"Titulo editado" in editada.data
    assert b"Editar pregunta" in editada.data

    listado = client.get("/web/preguntas/").get_data(as_text=True)
    assert "Eliminar" not in listado
    assert "Editar</a>" not in listado
    assert f"/web/preguntas/{pregunta['id']}" in listado

    otro = crear_usuario("otro@example.com")
    client.get("/logout")
    client.post(
        "/login",
        data={
            "correo": otro["correo_electronico"],
            "contrasena": "password123",
        },
    )
    assert client.get(
        f"/web/preguntas/{pregunta['id']}/editar"
    ).status_code == 403
    assert client.post(
        f"/web/preguntas/{pregunta['id']}/editar",
        data={
            "titulo": "Titulo ajeno",
            "texto": "Texto",
            "categoria_id": categoria["id"],
        },
    ).status_code == 403

    client.get("/logout")
    client.post(
        "/login",
        data={
            "correo": usuario["correo_electronico"],
            "contrasena": "password123",
        },
    )
    denegada = client.post(
        f"/web/preguntas/{pregunta['id']}/eliminar",
    )
    assert denegada.status_code == 403

    client.get("/logout")
    administrador = crear_admin()
    client.post(
        "/login",
        data={"correo": administrador, "contrasena": "password123"},
    )
    borrada = client.post(
        f"/web/preguntas/{pregunta['id']}/eliminar",
        follow_redirects=True,
    )
    assert b"Titulo editado" not in borrada.data


def test_abm_respuestas(client, crear_usuario, crear_pregunta, crear_admin):
    usuario = crear_usuario("web@example.com")
    pregunta = crear_pregunta()
    client.post(
        "/login",
        data={
            "correo": usuario["correo_electronico"],
            "contrasena": "password123",
        },
    )

    creada = client.post(
        "/web/respuestas/nueva",
        data={
            "texto": "Respuesta web",
            "pregunta_id": pregunta["id"],
        },
        follow_redirects=True,
    )
    assert b"Respuesta web" in creada.data
    assert "Editar" not in creada.get_data(as_text=True)

    respuesta = client.get("/respuestas/").get_json()[0]
    assert respuesta["autor_id"] == usuario["id"]

    denegada = client.post(
        f"/web/respuestas/{respuesta['id']}/eliminar",
    )
    assert denegada.status_code == 403

    client.get("/logout")
    administrador = crear_admin()
    client.post(
        "/login",
        data={"correo": administrador, "contrasena": "password123"},
    )
    borrada = client.post(
        f"/web/respuestas/{respuesta['id']}/eliminar",
        follow_redirects=True,
    )
    assert client.get("/respuestas/").get_json() == []
    assert b"Respuesta web" not in borrada.data


def test_detalle_pregunta_muestra_autor_y_respuestas(
    client,
    crear_usuario,
    crear_pregunta,
):
    usuario = crear_usuario("autor@example.com")
    pregunta = crear_pregunta()
    respuesta = client.post(
        "/respuestas/",
        json={
            "texto": "Una respuesta",
            "pregunta_id": pregunta["id"],
            "autor_id": usuario["id"],
            "tipo": "usuario",
        },
    ).get_json()
    client.post(
        "/login",
        data={
            "correo": usuario["correo_electronico"],
            "contrasena": "password123",
        },
    )

    detalle = client.get(
        f"/web/preguntas/{pregunta['id']}"
    ).get_data(as_text=True)

    assert pregunta["titulo"] in detalle
    assert pregunta["texto"] in detalle
    assert "usuario@example.com" in detalle
    assert "Una respuesta" in detalle
    assert "autor@example.com" in detalle
    assert "Publicar respuesta" in detalle
    assert "autor_id" not in detalle
    assert "Editar" not in detalle
    assert "Aceptar" not in detalle

    assert client.post(
        f"/web/respuestas/{respuesta['id']}/aceptar",
        data={"aceptada": "1"},
    ).status_code == 403


def test_aceptar_desaceptar_y_cambiar_voto(client, crear_respuesta):
    respuesta = crear_respuesta()
    client.post(
        "/login",
        data={
            "correo": "usuario@example.com",
            "contrasena": "password123",
        },
    )

    detalle = client.get(
        f"/web/preguntas/{respuesta['pregunta_id']}"
    ).get_data(as_text=True)
    assert "Sí" in detalle
    assert "No" in detalle
    assert "Aceptar" in detalle

    aceptada = client.post(
        f"/web/respuestas/{respuesta['id']}/aceptar",
        data={"aceptada": "1"},
        follow_redirects=True,
    )
    aceptada_texto = aceptada.get_data(as_text=True)
    assert "Aceptación actualizada" in aceptada_texto
    assert "Aceptada" in aceptada_texto

    desaceptada = client.post(
        f"/web/respuestas/{respuesta['id']}/aceptar",
        data={"aceptada": "0"},
        follow_redirects=True,
    )
    desaceptada_texto = desaceptada.get_data(as_text=True)
    assert "Aceptación actualizada" in desaceptada_texto
    assert "Aceptada" not in desaceptada_texto

    votada = client.post(
        f"/web/respuestas/{respuesta['id']}/votar",
        data={"valor": "1"},
        follow_redirects=True,
    )
    assert b"Voto registrado" in votada.data
    assert client.get("/respuestas/").get_json()[0]["puntuacion"] == 1

    cambiada = client.post(
        f"/web/respuestas/{respuesta['id']}/votar",
        data={"valor": "-1"},
        follow_redirects=True,
    )
    assert b"Voto actualizado" in cambiada.data
    assert client.get("/respuestas/").get_json()[0]["puntuacion"] == -1


def test_registro_web(client):
    assert client.get("/registro").status_code == 200

    registrado = client.post(
        "/registro",
        data={
            "correo": "nuevo@example.com",
            "contrasena": "password123",
        },
    )

    assert registrado.status_code == 302
    assert client.get("/web/preguntas/").status_code == 200

    client.get("/logout")
    reingresado = client.post(
        "/login",
        data={
            "correo": "nuevo@example.com",
            "contrasena": "password123",
        },
    )
    assert reingresado.status_code == 302

    client.get("/logout")
    duplicado = client.post(
        "/registro",
        data={
            "correo": "nuevo@example.com",
            "contrasena": "password123",
        },
        follow_redirects=True,
    )
    assert b"ya esta registrado" in duplicado.data


def test_crear_pregunta_con_tags(client, crear_usuario, crear_categoria):
    usuario = crear_usuario("web@example.com")
    categoria = crear_categoria("Python")
    tag_sql = client.post(
        "/tags/", json={"descripcion": "sql"}
    ).get_json()
    tag_orm = client.post(
        "/tags/", json={"descripcion": "orm"}
    ).get_json()
    client.post(
        "/login",
        data={
            "correo": usuario["correo_electronico"],
            "contrasena": "password123",
        },
    )

    formulario = client.get("/web/preguntas/nueva").get_data(as_text=True)
    assert "tag_ids" in formulario
    assert "tags_nuevos" not in formulario

    client.post(
        "/web/preguntas/nueva",
        data={
            "titulo": "Pregunta con tags",
            "texto": "Texto",
            "categoria_id": categoria["id"],
            "tag_ids": [tag_sql["id"], tag_orm["id"]],
        },
    )

    pregunta = next(
        pregunta
        for pregunta in client.get("/preguntas/").get_json()
        if pregunta["titulo"] == "Pregunta con tags"
    )
    descripciones = {
        tag["descripcion"]
        for tag in client.get(
            f"/preguntas/{pregunta['id']}/tags"
        ).get_json()
    }

    assert pregunta["usuario_id"] == usuario["id"]
    assert descripciones == {"sql", "orm"}

    detalle = client.get(
        f"/web/preguntas/{pregunta['id']}"
    ).get_data(as_text=True)
    assert f"/web/preguntas/por-tag/{tag_sql['id']}" in detalle
    assert f"/web/preguntas/por-categoria/{categoria['id']}" in detalle

    por_tag = client.get(
        f"/web/preguntas/por-tag/{tag_sql['id']}"
    ).get_data(as_text=True)
    assert "Tag: sql" in por_tag
    assert "Pregunta con tags" in por_tag

    por_categoria = client.get(
        f"/web/preguntas/por-categoria/{categoria['id']}"
    ).get_data(as_text=True)
    assert "Categoría: Python" in por_categoria
    assert "Pregunta con tags" in por_categoria


def test_admin_requerido(client, crear_usuario):
    usuario = crear_usuario("user@example.com")
    client.post(
        "/login",
        data={
            "correo": usuario["correo_electronico"],
            "contrasena": "password123",
        },
    )

    for ruta in ("/admin/", "/admin/tags/", "/admin/categorias/"):
        assert client.get(ruta).status_code == 403

    assert client.post(
        "/admin/tags/nueva",
        data={"descripcion": "denegado"},
    ).status_code == 403

    client.get("/logout")
    assert client.get("/admin/").status_code == 302


def test_abm_tags_admin(client, crear_admin):
    correo = crear_admin()
    client.post(
        "/login",
        data={"correo": correo, "contrasena": "password123"},
    )

    assert "Administración" in client.get(
        "/web/preguntas/"
    ).get_data(as_text=True)

    creada = client.post(
        "/admin/tags/nueva",
        data={"descripcion": "orm"},
        follow_redirects=True,
    )
    assert b"orm" in creada.data

    tag = client.get("/tags/").get_json()[0]
    assert f"/web/preguntas/por-tag/{tag['id']}" in creada.get_data(
        as_text=True
    )
    editada = client.post(
        f"/admin/tags/{tag['id']}/editar",
        data={"descripcion": "sql"},
        follow_redirects=True,
    )
    assert b"sql" in editada.data

    client.post(
        f"/admin/tags/{tag['id']}/eliminar",
        follow_redirects=True,
    )
    assert client.get("/tags/").get_json() == []


def test_abm_categorias_admin(client, crear_admin):
    correo = crear_admin()
    client.post(
        "/login",
        data={"correo": correo, "contrasena": "password123"},
    )

    creada = client.post(
        "/admin/categorias/nueva",
        data={"descripcion": "Python"},
        follow_redirects=True,
    )
    assert b"Python" in creada.data

    categoria = client.get("/categorias/").get_json()[0]
    assert f"/web/preguntas/por-categoria/{categoria['id']}" in creada.get_data(
        as_text=True
    )
    editada = client.post(
        f"/admin/categorias/{categoria['id']}/editar",
        data={"descripcion": "Flask"},
        follow_redirects=True,
    )
    assert b"Flask" in editada.data

    client.post(
        f"/admin/categorias/{categoria['id']}/eliminar",
        follow_redirects=True,
    )
    assert client.get("/categorias/").get_json() == []


def test_cli_crear_admin_no_duplica(app, crear_admin):
    correo = crear_admin()

    resultado = app.test_cli_runner().invoke(args=["crear-admin", correo])

    assert "ya es administrador" in resultado.output
