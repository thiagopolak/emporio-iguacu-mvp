from flask_wtf import FlaskForm
from wtforms import SelectField, SubmitField
from wtforms.validators import DataRequired


STATUS_ENCOMENDA = [
    ("recebida", "Recebida"),
    ("em_preparacao", "Em preparação"),
    ("pronta", "Pronta para retirada"),
    ("concluida", "Concluída"),
    ("cancelada", "Cancelada")
]


class AtualizarStatusEncomendaForm(FlaskForm):

    status = SelectField(
        "Status da encomenda",
        choices=STATUS_ENCOMENDA,
        validators=[DataRequired()]
    )

    submit = SubmitField("Atualizar status")