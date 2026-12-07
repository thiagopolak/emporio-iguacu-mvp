import re

from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import (
    DataRequired,
    Length,
    Optional,
    Regexp,
    ValidationError
)


class EncomendaForm(FlaskForm):
    nome = StringField(
        "Nome completo",
        validators=[
            DataRequired(message="Informe seu nome."),
            Length(max=120)
        ]
    )

    telefone = StringField(
        "Telefone com DDD",
        validators=[
            DataRequired(message="Informe seu telefone."),
            Length(min=10, max=20),
            Regexp(
                r"^[0-9\s()+.-]+$",
                message="Informe um telefone válido."
            )
        ]
    )

    observacoes = TextAreaField(
        "Observações (opcional)",
        validators=[
            Optional(),
            Length(max=500)
        ]
    )

    submit = SubmitField("Enviar solicitação")

    def validate_telefone(self, field):
        numeros = re.sub(r"\D", "", field.data or "")

        if len(numeros) < 10 or len(numeros) > 13:
            raise ValidationError(
                "Informe um telefone com DDD e número válido."
            )

        # Armazena o telefone somente com números.
        field.data = numeros