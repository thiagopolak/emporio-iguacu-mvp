
from flask_wtf import FlaskForm
from flask_wtf.file import (
    FileField,
    FileRequired,
    FileAllowed
)
from wtforms import SubmitField


class ImagemProdutoForm(FlaskForm):

    imagem = FileField(
        "Fotografia do produto",
        validators=[
            FileRequired(
                message="Selecione uma fotografia."
            ),
            FileAllowed(
                ["jpg", "jpeg", "png", "webp"],
                message="Utilize JPG, PNG ou WebP."
            )
        ]
    )

    submit = SubmitField("Enviar fotografia")
