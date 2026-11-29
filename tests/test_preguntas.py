def test_crear_y_listar_preguntas(client, crear_pregunta):
    pregunta = crear_pregunta()

    listado = client.get("/preguntas/")
    obtenida = client.get(f"/preguntas/{pregunta['id']}")

    assert listado.status_code == 200
    assert len(listado.get_json()) == 1
    assert obtenida.status_code == 200
    assert obtenida.get_json()["titulo"] == "Titulo"
    assert "fecha" in obtenida.get_json()


def test_pregunta_inexistente(client):
    assert client.get("/preguntas/999").status_code == 404


def test_validacion_pregunta(client, crear_categoria, crear_usuario):
    categoria = crear_categoria()
    usuario = crear_usuario()

    assert client.post("/preguntas/", json={}).status_code == 400
    assert client.post(
        "/preguntas/",
        json={
            "titulo": "",
            "texto": "Texto",
            "categoria_id": categoria["id"],
            "usuario_id": usuario["id"],
        },
    ).status_code == 400
    assert client.post(
        "/preguntas/",
        json={
            "titulo": "Titulo",
            "texto": "Texto",
            "categoria_id": True,
            "usuario_id": usuario["id"],
        },
    ).status_code == 400


def test_referencias_inexistentes(client, crear_categoria, crear_usuario):
    categoria = crear_categoria()
    usuario = crear_usuario()

    base = {"titulo": "Titulo", "texto": "Texto"}

    assert client.post(
        "/preguntas/",
        json={**base, "categoria_id": 999, "usuario_id": usuario["id"]},
    ).status_code == 404
    assert client.post(
        "/preguntas/",
        json={**base, "categoria_id": categoria["id"], "usuario_id": 999},
    ).status_code == 404


def test_actualizar_pregunta(client, crear_pregunta):
    pregunta = crear_pregunta()

    response = client.put(
        f"/preguntas/{pregunta['id']}",
        json={"titulo": "Nuevo titulo", "texto": "Nuevo texto"},
    )

    assert response.status_code == 200
    assert response.get_json()["titulo"] == "Nuevo titulo"


def test_asociar_listar_y_desasociar_tag(client, crear_pregunta):
    pregunta = crear_pregunta()
    tag = client.post(
        "/tags/", json={"descripcion": "orm"}
    ).get_json()

    asociado = client.post(
        f"/preguntas/{pregunta['id']}/tags",
        json={"tag_id": tag["id"]},
    )
    assert asociado.status_code == 201

    duplicado = client.post(
        f"/preguntas/{pregunta['id']}/tags",
        json={"tag_id": tag["id"]},
    )
    assert duplicado.status_code == 409

    listado = client.get(f"/preguntas/{pregunta['id']}/tags")
    assert [item["id"] for item in listado.get_json()] == [tag["id"]]

    desasociado = client.delete(
        f"/preguntas/{pregunta['id']}/tags/{tag['id']}"
    )
    assert desasociado.status_code == 200
    assert client.get(
        f"/preguntas/{pregunta['id']}/tags"
    ).get_json() == []


def test_no_eliminar_pregunta_con_respuestas(client, crear_respuesta):
    respuesta = crear_respuesta()

    response = client.delete(f"/preguntas/{respuesta['pregunta_id']}")

    assert response.status_code == 409


def test_eliminar_pregunta(client, crear_pregunta):
    pregunta = crear_pregunta()

    response = client.delete(f"/preguntas/{pregunta['id']}")

    assert response.status_code == 200
    assert client.get(f"/preguntas/{pregunta['id']}").status_code == 404
