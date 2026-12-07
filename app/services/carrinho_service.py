from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from flask import session
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app.extensions import db
from app.models import VariacaoProduto


TRES_CASAS = Decimal("0.001")
DUAS_CASAS = Decimal("0.01")


def converter_quantidade(valor):
    """
    Converte a quantidade para Decimal.
    Aceita ponto ou vírgula e limita a três casas decimais.
    """
    try:
        quantidade = Decimal(str(valor).strip().replace(",", "."))

        if not quantidade.is_finite() or quantidade <= 0:
            return None

        quantidade_normalizada = quantidade.quantize(TRES_CASAS)

        if quantidade != quantidade_normalizada:
            return None

        return quantidade_normalizada

    except (InvalidOperation, ValueError, TypeError, AttributeError):
        return None


def obter_carrinho():
    """
    Consulta as variações no banco e monta os itens do carrinho.
    A sessão armazena somente o ID da variação e a quantidade.
    """

    dados = session.get("carrinho", {})

    if not isinstance(dados, dict):
        dados = {}

    ids = []

    for chave in list(dados.keys()):
        try:
            ids.append(int(chave))
        except (ValueError, TypeError):
            dados.pop(chave, None)

    if not ids:
        session["carrinho"] = dados
        return [], Decimal("0.00")

    consulta = (
        select(VariacaoProduto)
        .options(joinedload(VariacaoProduto.produto))
        .where(VariacaoProduto.id.in_(ids))
    )

    variacoes = db.session.scalars(consulta).all()

    variacoes_por_id = {
        str(variacao.id): variacao
        for variacao in variacoes
    }

    itens = []
    total = Decimal("0.00")

    for chave in list(dados.keys()):
        variacao = variacoes_por_id.get(chave)
        quantidade = converter_quantidade(dados[chave])

        # Remove variações inexistentes ou produtos inativos.
        if (
            variacao is None
            or not variacao.ativo
            or variacao.produto is None
            or not variacao.produto.ativo
            or quantidade is None
        ):
            dados.pop(chave, None)
            continue

        preco_unitario = Decimal(str(variacao.preco))

        subtotal = (quantidade * preco_unitario).quantize(
            DUAS_CASAS,
            rounding=ROUND_HALF_UP
        )

        itens.append({
            "variacao": variacao,
            "quantidade": quantidade,
            "preco_unitario": preco_unitario,
            "subtotal": subtotal
        })

        total += subtotal

    session["carrinho"] = dados

    return itens, total.quantize(DUAS_CASAS)