import os

import pytest

from sqlalchemy import URL

from app import create_app
from app.extensions import db
from app.models import Categoria, Produto, VariacaoProduto, Usuario


def criar_url_banco_teste():
    """
    Monta a conexão exclusivamente para o banco de testes.
    Impede que a suíte utilize acidentalmente o banco da loja.
    """

    banco = os.getenv(
        "TEST_DB_NAME",
        "emporio_iguacu_test"
    )

    if banco != "emporio_iguacu_test":
        raise RuntimeError(
            "A suíte somente pode utilizar "
            "o banco emporio_iguacu_test."
        )

    usuario = os.getenv("DB_USER")
    senha = os.getenv("DB_PASSWORD")

    if not usuario or not senha:
        raise RuntimeError(
            "Configure DB_USER e DB_PASSWORD no arquivo .env."
        )

    return URL.create(
        drivername="postgresql+psycopg",
        username=usuario,
        password=senha,
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=banco
    )


@pytest.fixture
def app():

    app = create_app({
        "TESTING": True,
        "SECRET_KEY": "chave-exclusiva-de-testes",
        "SQLALCHEMY_DATABASE_URI": criar_url_banco_teste(),
        "SQLALCHEMY_TRACK_MODIFICATIONS": False,
        "WTF_CSRF_ENABLED": False,
        "SESSION_COOKIE_SECURE": False
    })

    with app.app_context():

        db.create_all()

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def admin_user(app):

    usuario = Usuario(
        nome="Administrador de Teste",
        email="admin-teste@example.com",
        ativo=True
    )

    usuario.definir_senha("SenhaTeste#2026!")

    db.session.add(usuario)
    db.session.commit()

    return usuario


@pytest.fixture
def sample_catalog(app):

    categoria = Categoria(
        nome="Castanhas e oleaginosas",
        descricao="Categoria de teste",
        ativo=True
    )

    db.session.add(categoria)
    db.session.flush()

    produto = Produto(
        categoria_id=categoria.id,
        nome="Castanha de caju",
        descricao="Castanha para teste",
        ativo=True
    )

    db.session.add(produto)
    db.session.flush()

    variacao = VariacaoProduto(
        produto_id=produto.id,
        nome="Torrada com sal",
        preco=90.00,
        unidade_venda="kg",
        ativo=True
    )

    db.session.add(variacao)
    db.session.commit()

    return {
        "categoria": categoria,
        "produto": produto,
        "variacao": variacao
    }