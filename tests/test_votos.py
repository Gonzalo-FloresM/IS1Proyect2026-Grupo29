def test_crear_y_listar_votos(client, crear_respuesta):
    respuesta = crear_respuesta()

    response = client.post(
        "/votos/",
        json={
            "usuario_id": respuesta["autor_id"],
            "respuesta_id": respuesta["id"],
            "valor": 1,
        },
    )

    assert response.status_code == 201
    assert response.get_json()["valor"] == 1

    listado = client.get("/votos/")
    assert listado.status_code == 200
    assert len(listado.get_json()) == 1
    assert client.get(
        f"/votos/{response.get_json()['id']}"
    ).status_code == 200


def test_voto_duplicado(client, crear_respuesta):
    respuesta = crear_respuesta()
    cuerpo = {
        "usuario_id": respuesta["autor_id"],
        "respuesta_id": respuesta["id"],
        "valor": 1,
    }

    assert client.post("/votos/", json=cuerpo).status_code == 201
    assert client.post("/votos/", json=cuerpo).status_code == 409


def test_validacion_voto(client, crear_respuesta):
    respuesta = crear_respuesta()

    base = {
        "usuario_id": respuesta["autor_id"],
        "respuesta_id": respuesta["id"],
    }

    for valor in (0, 2, True, "1"):
        response = client.post("/votos/", json={**base, "valor": valor})
        assert response.status_code == 400


def test_referencias_inexistentes(client, crear_respuesta):
    respuesta = crear_respuesta()

    assert client.post(
        "/votos/",
        json={
            "usuario_id": 999,
            "respuesta_id": respuesta["id"],
            "valor": 1,
        },
    ).status_code == 404
    assert client.post(
        "/votos/",
        json={
            "usuario_id": respuesta["autor_id"],
            "respuesta_id": 999,
            "valor": 1,
        },
    ).status_code == 404
    assert client.get("/votos/999").status_code == 404


def test_voto_actualiza_puntuacion(client, crear_respuesta):
    respuesta = crear_respuesta()
    voto = client.post(
        "/votos/",
        json={
            "usuario_id": respuesta["autor_id"],
            "respuesta_id": respuesta["id"],
            "valor": 1,
        },
    ).get_json()

    assert client.get(
        f"/respuestas/{respuesta['id']}"
    ).get_json()["puntuacion"] == 1

    actualizado = client.put(
        f"/votos/{voto['id']}", json={"valor": -1}
    )
    assert actualizado.status_code == 200
    assert client.get(
        f"/respuestas/{respuesta['id']}"
    ).get_json()["puntuacion"] == -1


def test_eliminar_voto(client, crear_respuesta):
    respuesta = crear_respuesta()
    voto = client.post(
        "/votos/",
        json={
            "usuario_id": respuesta["autor_id"],
            "respuesta_id": respuesta["id"],
            "valor": 1,
        },
    ).get_json()

    response = client.delete(f"/votos/{voto['id']}")

    assert response.status_code == 200
    assert client.get(f"/votos/{voto['id']}").status_code == 404
