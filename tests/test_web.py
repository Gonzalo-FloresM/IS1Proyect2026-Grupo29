def test_pagina_usuarios_html(client, crear_usuario):
    crear_usuario("web@example.com")

    response = client.get("/users/")

    assert response.status_code == 200
    assert response.content_type.startswith("text/html")
    assert b"web@example.com" in response.data
    assert b"/static/css/app.css" in response.data


def test_css_estatico(client):
    response = client.get("/static/css/app.css")

    assert response.status_code == 200
