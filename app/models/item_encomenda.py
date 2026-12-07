from app.extensions import db


class ItemEncomenda(db.Model):
    __tablename__ = "itens_encomenda"

    id = db.Column(db.Integer, primary_key=True)

    encomenda_id = db.Column(
        db.Integer,
        db.ForeignKey("encomendas.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    variacao_produto_id = db.Column(
        db.Integer,
        db.ForeignKey("variacoes_produtos.id", ondelete="RESTRICT"),
        nullable=False
    )

    # Dados históricos do produto no momento da compra.
    produto_nome = db.Column(db.String(120), nullable=False)
    variacao_nome = db.Column(db.String(120), nullable=False)
    unidade_venda = db.Column(db.String(20), nullable=False)

    quantidade = db.Column(db.Numeric(10, 3), nullable=False)
    preco_unitario = db.Column(db.Numeric(10, 2), nullable=False)
    subtotal = db.Column(db.Numeric(10, 2), nullable=False)

    encomenda = db.relationship(
        "Encomenda",
        back_populates="itens"
    )

    variacao = db.relationship("VariacaoProduto")