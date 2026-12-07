
import warnings
from pathlib import Path
from uuid import uuid4

from flask import current_app
from PIL import Image, ImageOps, UnidentifiedImageError


FORMATOS_PERMITIDOS = {"JPEG", "PNG", "WEBP"}
PIXELS_MAXIMOS = 20_000_000
DIMENSAO_MAXIMA = (1600, 1600)


class ErroImagemProduto(ValueError):
    """Erro de validação ou armazenamento de imagem."""


def diretorio_imagens():
    diretorio = (
        Path(current_app.static_folder)
        / "uploads"
        / "produtos"
    )

    diretorio.mkdir(parents=True, exist_ok=True)

    return diretorio


def salvar_imagem_produto(arquivo):

    if not arquivo or not arquivo.filename:
        raise ErroImagemProduto(
            "Selecione uma imagem para enviar."
        )

    try:
        arquivo.stream.seek(0)

        with warnings.catch_warnings():
            warnings.simplefilter(
                "error",
                Image.DecompressionBombWarning
            )

            with Image.open(arquivo.stream) as imagem:
                if imagem.format not in FORMATOS_PERMITIDOS:
                    raise ErroImagemProduto(
                        "Formato inválido. Utilize JPG, PNG ou WebP."
                    )

                if imagem.width * imagem.height > PIXELS_MAXIMOS:
                    raise ErroImagemProduto(
                        "A resolução da imagem é muito grande."
                    )

                imagem.verify()

            arquivo.stream.seek(0)

            with Image.open(arquivo.stream) as imagem:
                imagem = ImageOps.exif_transpose(imagem)

                imagem.thumbnail(
                    DIMENSAO_MAXIMA,
                    Image.Resampling.LANCZOS
                )

                if "A" in imagem.getbands():
                    imagem = imagem.convert("RGBA")
                else:
                    imagem = imagem.convert("RGB")

                nome_arquivo = f"{uuid4().hex}.webp"

                destino = diretorio_imagens() / nome_arquivo

                imagem.save(
                    destino,
                    format="WEBP",
                    quality=85,
                    method=6
                )

        return nome_arquivo

    except ErroImagemProduto:
        raise

    except (
        UnidentifiedImageError,
        OSError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning
    ) as erro:

        raise ErroImagemProduto(
            "Não foi possível processar a imagem. "
            "Verifique se o arquivo é válido."
        ) from erro


def remover_imagem_produto(nome_arquivo):

    if not nome_arquivo:
        return

    # Impede caminhos arbitrários ou nomes manipulados.
    if (
        Path(nome_arquivo).name != nome_arquivo
        or not nome_arquivo.endswith(".webp")
    ):
        return

    caminho = diretorio_imagens() / nome_arquivo

    try:
        caminho.unlink(missing_ok=True)
    except OSError:
        current_app.logger.warning(
            "Não foi possível remover a imagem %s",
            nome_arquivo
        )
