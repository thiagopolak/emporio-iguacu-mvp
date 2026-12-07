import pytest


@pytest.mark.integration
def test_catalogo_vazio(client):

    resposta = client.get("/")

    assert resposta.status_code == 200
    assert b"Nosso catalogo esta sendo preparado!" in resposta.data or (
        "Nosso catálogo está sendo preparado!".encode("utf-8")
        in resposta.data
    )


@pytest.mark.integration
def test_catalogo_exibe_produtos_do_banco(
    client,
    sample_catalog
):

    resposta = client.get("/")

    assert resposta.status_code == 200
    assert "Castanha de caju".encode() in resposta.data
    assert "Torrada com sal".encode() in resposta.data
    assert "90,00".encode() in resposta.data


@pytest.mark.integration
def test_catalogo_nao_exibe_produto_inativo(
    client,
    sample_catalog,
    app
):

    from app.extensions import db

    produto = sample_catalog["produto"]

    produto.ativo = False

    db.session.commit()

    resposta = client.get("/")

    assert resposta.status_code == 200
    assert "Castanha de caju".encode() not in resposta.data
    