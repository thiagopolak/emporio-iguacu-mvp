from sqlalchemy.sql import func
from app.extensions import db


class Cliente(db.Model):
    __tablename__ = "clientes"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    telefone = db.Column(db.String(20), nullable=False, index=True)

    criado_em = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    encomendas = db.relationship(
        "Encomenda",
        back_populates="cliente"
    )