def test_crear_y_listar_tags(client):
    response = client.post("/tags/", json={"descripcion": "  orm  "})
    assert response.status_code == 201
    assert response.get_json()["descripcion"] == "orm"

    listado = client.get("/tags/")

    assert listado.status_code == 200
    assert [tag["descripcion"] for tag in listado.get_json()] == ["orm"]


def test_tag_duplicado(client):
    client.post("/tags/", json={"descripcion": "orm"})

    response = client.post("/tags/", json={"descripcion": "orm"})

    assert response.status_code == 409


def test_crear_tag_invalido(client):
    assert client.post("/tags/", json={}).status_code == 400
    assert client.post(
        "/tags/", json={"descripcion": "   "}
    ).status_code == 400
    assert client.post(
        "/tags/", json={"descripcion": 123}
    ).status_code == 400


def test_actualizar_tag(client):
    tag = client.post(
        "/tags/", json={"descripcion": "viejo"}
    ).get_json()

    response = client.put(
        f"/tags/{tag['id']}", json={"descripcion": "nuevo"}
    )

    assert response.status_code == 200
    assert response.get_json()["descripcion"] == "nuevo"


def test_actualizar_tag_duplicado(client):
    primero = client.post(
        "/tags/", json={"descripcion": "uno"}
    ).get_json()
    segundo = client.post(
        "/tags/", json={"descripcion": "dos"}
    ).get_json()

    response = client.put(
        f"/tags/{segundo['id']}", json={"descripcion": "uno"}
    )

    assert response.status_code == 409
    assert primero["id"] != segundo["id"]


def test_tag_inexistente(client):
    assert client.get("/tags/999").status_code == 404
    assert client.put(
        "/tags/999", json={"descripcion": "x"}
    ).status_code == 404
    assert client.delete("/tags/999").status_code == 404


def test_eliminar_tag_asociado(client, crear_pregunta):
    pregunta = crear_pregunta()
    tag = client.post(
        "/tags/", json={"descripcion": "orm"}
    ).get_json()
    assert client.post(
        f"/preguntas/{pregunta['id']}/tags",
        json={"tag_id": tag["id"]},
    ).status_code == 201

    response = client.delete(f"/tags/{tag['id']}")

    assert response.status_code == 200
    assert client.get(f"/tags/{tag['id']}").status_code == 404
    assert client.get(
        f"/preguntas/{pregunta['id']}/tags"
    ).get_json() == []
