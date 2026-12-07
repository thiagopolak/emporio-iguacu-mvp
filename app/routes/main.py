from flask import Blueprint, render_template

from app.services.catalogo_service import (
    listar_categorias_com_produtos
)

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():

    categorias = listar_categorias_com_produtos()

    return render_template(
        "index.html",
        categorias=categorias
    )