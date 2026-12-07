from app.extensions import db
from app.models import Cliente, Encomenda, ItemEncomenda
from app.services.carrinho_service import obter_carrinho


def registrar_encomenda(nome, telefone, observacoes=None):
    """
    Registra a encomenda e seus itens no banco de dados.

    Os preços e subtotais são recuperados pelo serviço do carrinho,
    que consulta os valores atuais no banco.
    """

    itens, total = obter_carrinho()

    if not itens:
        raise ValueError("Não existem produtos no carrinho.")

    cliente = Cliente(
        nome=nome.strip(),
        telefone=telefone
    )

    encomenda = Encomenda(
        cliente=cliente,
        cliente_nome=nome.strip(),
        cliente_telefone=telefone,
        status="recebida",
        total=total,
        observacoes=observacoes.strip() if observacoes else None
    )

    for item in itens:
        variacao = item["variacao"]

        item_encomenda = ItemEncomenda(
            variacao=variacao,
            produto_nome=variacao.produto.nome,
            variacao_nome=variacao.nome,
            unidade_venda=variacao.unidade_venda,
            quantidade=item["quantidade"],
            preco_unitario=item["preco_unitario"],
            subtotal=item["subtotal"]
        )

        encomenda.itens.append(item_encomenda)

    db.session.add(encomenda)

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return encomenda