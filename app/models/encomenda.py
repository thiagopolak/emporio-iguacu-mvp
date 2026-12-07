from sqlalchemy.sql import func
from app.extensions import db


class Encomenda(db.Model):
    __tablename__ = "encomendas"

    id = db.Column(db.Integer, primary_key=True)

    cliente_id = db.Column(
        db.Integer,
        db.ForeignKey("clientes.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    # Cópia dos dados do cliente no momento do pedido.
    # Assim, alterações futuras no cadastro não modificam o histórico.
    cliente_nome = db.Column(db.String(120), nullable=False)
    cliente_telefone = db.Column(db.String(20), nullable=False)

    status = db.Column(
        db.String(30),
        nullable=False,
        default="recebida",
        server_default="recebida"
    )

    total = db.Column(db.Numeric(10, 2), nullable=False)
    observacoes = db.Column(db.Text, nullable=True)

    criado_em = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    cliente = db.relationship(
        "Cliente",
        back_populates="encomendas"
    )

    itens = db.relationship(
        "ItemEncomenda",
        back_populates="encomenda",
        cascade="all, delete-orphan"
    )