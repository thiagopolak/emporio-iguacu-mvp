import pytest


@pytest.mark.integration
def test_login_page_carrega(client):

    resposta = client.get("/admin/login")

    assert resposta.status_code == 200
    assert "Área administrativa".encode("utf-8") in resposta.data


@pytest.mark.integration
def test_login_valido(client, admin_user):

    resposta = client.post(
        "/admin/login",
        data={
            "email": "admin-teste@example.com",
            "senha": "SenhaTeste#2026!"
        },
        follow_redirects=True
    )

    assert resposta.status_code == 200
    assert b"Painel administrativo" in resposta.data


@pytest.mark.integration
def test_login_invalido(client, admin_user):

    resposta = client.post(
        "/admin/login",
        data={
            "email": "admin-teste@example.com",
            "senha": "senha-incorreta"
        }
    )

    assert resposta.status_code == 200
    assert b"E-mail ou senha invalidos." in resposta.data or (
        "E-mail ou senha inválidos.".encode("utf-8")
        in resposta.data
    )


@pytest.mark.integration
def test_usuario_inativo_nao_consegue_login(
    app,
    client
):

    from app.extensions import db
    from app.models import Usuario

    usuario = Usuario(
        nome="Usuário Inativo",
        email="inativo@example.com",
        ativo=False
    )

    usuario.definir_senha("SenhaTeste#2026!")

    db.session.add(usuario)
    db.session.commit()

    resposta = client.post(
        "/admin/login",
        data={
            "email": "inativo@example.com",
            "senha": "SenhaTeste#2026!"
        }
    )

    assert resposta.status_code == 200
    assert b"E-mail ou senha" in resposta.data


@pytest.mark.integration
def test_dashboard_exige_autenticacao(client):

    resposta = client.get("/admin/")

    assert resposta.status_code == 302
    assert "/admin/login" in resposta.location


@pytest.mark.integration
def test_logout(client, admin_user):

    client.post(
        "/admin/login",
        data={
            "email": "admin-teste@example.com",
            "senha": "SenhaTeste#2026!"
        }
    )

    resposta = client.post(
        "/admin/logout",
        follow_redirects=True
    )

    assert resposta.status_code == 200
    assert resposta.request.path == "/admin/login"