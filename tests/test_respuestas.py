def test_crear_y_listar_respuestas(client, crear_respuesta):
    respuesta = crear_respuesta()

    listado = client.get("/respuestas/")
    obtenida = client.get(f"/respuestas/{respuesta['id']}")

    assert listado.status_code == 200
    assert len(listado.get_json()) == 1
    assert obtenida.status_code == 200
    assert obtenida.get_json()["tipo"] == "usuario"
    assert obtenida.get_json()["puntuacion"] == 0
    assert obtenida.get_json()["aceptada"] is False


def test_respuesta_inexistente(client):
    assert client.get("/respuestas/999").status_code == 404


def test_validacion_respuesta(client, crear_pregunta, crear_usuario):
    pregunta = crear_pregunta()
    usuario = crear_usuario("autor@example.com")

    assert client.post("/respuestas/", json={}).status_code == 400
    assert client.post(
        "/respuestas/",
        json={
            "texto": "Texto",
            "pregunta_id": pregunta["id"],
            "autor_id": usuario["id"],
            "tipo": "otro",
        },
    ).status_code == 400


def test_autor_incompatible(client, crear_pregunta, crear_usuario):
    pregunta = crear_pregunta()
    usuario = crear_usuario("autor@example.com")

    response = client.post(
        "/respuestas/",
        json={
            "texto": "Texto",
            "pregunta_id": pregunta["id"],
            "autor_id": usuario["id"],
            "tipo": "agente_ia",
        },
    )

    assert response.status_code == 404


def test_crear_respuesta_de_agente(client, crear_pregunta, crear_agente):
    pregunta = crear_pregunta()
    agente_id = crear_agente()

    response = client.post(
        "/respuestas/",
        json={
            "texto": "Respuesta del agente",
            "pregunta_id": pregunta["id"],
            "autor_id": agente_id,
            "tipo": "agente_ia",
        },
    )

    assert response.status_code == 201
    assert response.get_json()["tipo"] == "agente_ia"


def test_actualizar_respuesta(client, crear_respuesta):
    respuesta = crear_respuesta()

    response = client.put(
        f"/respuestas/{respuesta['id']}",
        json={"texto": "Texto editado", "aceptada": True},
    )

    assert response.status_code == 200
    assert response.get_json()["texto"] == "Texto editado"
    assert response.get_json()["aceptada"] is True

    invalida = client.put(
        f"/respuestas/{respuesta['id']}",
        json={"aceptada": "si"},
    )
    assert invalida.status_code == 400


def test_no_eliminar_respuesta_con_votos(client, crear_respuesta):
    respuesta = crear_respuesta()
    assert client.post(
        "/votos/",
        json={
            "usuario_id": respuesta["autor_id"],
            "respuesta_id": respuesta["id"],
            "valor": 1,
        },
    ).status_code == 201

    response = client.delete(f"/respuestas/{respuesta['id']}")

    assert response.status_code == 409


def test_eliminar_respuesta(client, crear_respuesta):
    respuesta = crear_respuesta()

    response = client.delete(f"/respuestas/{respuesta['id']}")

    assert response.status_code == 200
    assert client.get(f"/respuestas/{respuesta['id']}").status_code == 404
