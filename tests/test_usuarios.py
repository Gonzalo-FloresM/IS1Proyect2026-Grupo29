def test_crear_usuario_no_devuelve_contrasena(client):
    response = client.post(
        "/usuarios/",
        json={
            "correo_electronico": "USER@Example.com",
            "contrasena": "password123",
        },
    )

    assert response.status_code == 201
    datos = response.get_json()
    assert datos["correo_electronico"] == "user@example.com"
    assert "contrasena" not in datos


def test_usuario_duplicado(client, crear_usuario):
    crear_usuario()

    response = client.post(
        "/usuarios/",
        json={
            "correo_electronico": "usuario@example.com",
            "contrasena": "password123",
        },
    )

    assert response.status_code == 409


def test_validacion_usuario(client):
    assert client.post("/usuarios/", json={}).status_code == 400
    assert client.post(
        "/usuarios/",
        json={"correo_electronico": "a@b.com", "contrasena": "corta"},
    ).status_code == 400


def test_obtener_usuario(client, crear_usuario):
    usuario = crear_usuario()

    response = client.get(f"/usuarios/{usuario['id']}")

    assert response.status_code == 200
    assert response.get_json() == {
        "id": usuario["id"],
        "correo_electronico": usuario["correo_electronico"],
    }
    assert client.get("/usuarios/999").status_code == 404


def test_actualizar_usuario(client, crear_usuario):
    usuario = crear_usuario()

    response = client.put(
        f"/usuarios/{usuario['id']}",
        json={
            "correo_electronico": "nuevo@example.com",
            "contrasena": "nuevapassword",
        },
    )

    assert response.status_code == 200
    assert response.get_json()["correo_electronico"] == "nuevo@example.com"
    assert "contrasena" not in response.get_json()


def test_no_eliminar_usuario_con_preguntas(client, crear_pregunta):
    pregunta = crear_pregunta()
    usuario_id = pregunta["usuario_id"]

    response = client.delete(f"/usuarios/{usuario_id}")

    assert response.status_code == 409


def test_eliminar_usuario(client, crear_usuario):
    usuario = crear_usuario()

    response = client.delete(f"/usuarios/{usuario['id']}")

    assert response.status_code == 200
    assert client.get(f"/usuarios/{usuario['id']}").status_code == 404
