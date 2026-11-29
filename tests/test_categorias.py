def test_crear_y_listar_categorias(client, crear_categoria):
    categoria = crear_categoria("Python")

    response = client.get("/categorias/")

    assert response.status_code == 200
    assert response.get_json() == [
        {"id": categoria["id"], "descripcion": "Python"}
    ]


def test_obtener_categoria(client, crear_categoria):
    categoria = crear_categoria()

    response = client.get(f"/categorias/{categoria['id']}")

    assert response.status_code == 200
    assert response.get_json()["descripcion"] == categoria["descripcion"]


def test_categoria_inexistente(client):
    assert client.get("/categorias/999").status_code == 404


def test_crear_categoria_sin_descripcion(client):
    response = client.post("/categorias/", json={})

    assert response.status_code == 400
    assert "error" in response.get_json()


def test_actualizar_y_eliminar_categoria(client, crear_categoria):
    categoria = crear_categoria()

    actualizada = client.put(
        f"/categorias/{categoria['id']}",
        json={"descripcion": "SQLAlchemy"},
    )

    assert actualizada.status_code == 200
    assert actualizada.get_json()["descripcion"] == "SQLAlchemy"

    eliminada = client.delete(f"/categorias/{categoria['id']}")

    assert eliminada.status_code == 200
    assert client.get(f"/categorias/{categoria['id']}").status_code == 404


def test_no_eliminar_categoria_con_preguntas(client, crear_pregunta):
    pregunta = crear_pregunta()

    response = client.delete(f"/categorias/{pregunta['categoria_id']}")

    assert response.status_code == 409
