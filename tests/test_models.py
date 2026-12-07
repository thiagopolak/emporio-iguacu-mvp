from decimal import Decimal

import pytest

from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import VariacaoProduto


@pytest.mark.unit
def test_relacionamento_entre_entidades(sample_catalog):

    categoria = sample_catalog["categoria"]
    produto = sample_catalog["produto"]
    variacao = sample_catalog["variacao"]

    assert produto.categoria == categoria
    assert categoria.produtos[0] == produto

    assert variacao.produto == produto
    assert produto.variacoes[0] == variacao


@pytest.mark.integration
def test_preco_deve_ser_positivo(sample_catalog):

    produto = sample_catalog["produto"]

    variacao = VariacaoProduto(
        produto_id=produto.id,
        nome="Preço inválido",
        preco=Decimal("-10.00"),
        unidade_venda="kg",
        ativo=True
    )

    db.session.add(variacao)

    with pytest.raises(IntegrityError):
        db.session.commit()

    db.session.rollback()


@pytest.mark.integration
def test_unidade_de_venda_deve_ser_valida(
    sample_catalog
):

    produto = sample_catalog["produto"]

    variacao = VariacaoProduto(
        produto_id=produto.id,
        nome="Unidade inválida",
        preco=Decimal("10.00"),
        unidade_venda="litro",
        ativo=True
    )

    db.session.add(variacao)

    with pytest.raises(IntegrityError):
        db.session.commit()

    db.session.rollback()
    