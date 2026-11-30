def test_no_hay_template_usuarios(client):
    assert client.get("/users/").status_code == 404
    assert client.get("/").status_code == 404


def test_css_estatico(client):
    response = client.get("/static/css/app.css")

    assert response.status_code == 200
