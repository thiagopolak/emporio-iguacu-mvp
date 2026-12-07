from decimal import Decimal

from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for
)
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app.extensions import db
from app.forms.carrinho_forms import CarrinhoForm
from app.models import VariacaoProduto
from app.services.carrinho_service import (
    converter_quantidade,
    obter_carrinho
)
from flask import abort, current_app
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import selectinload

from app.forms.encomenda_forms import EncomendaForm
from app.models import Encomenda
from app.services.encomenda_service import registrar_encomenda


carrinho_bp = Blueprint(
    "carrinho",
    __name__,
    url_prefix="/carrinho"
)


@carrinho_bp.route("/")
def visualizar():
    itens, total = obter_carrinho()

    return render_template(
        "carrinho/index.html",
        itens=itens,
        total=total,
        csrf_form=CarrinhoForm()
    )


@carrinho_bp.route("/adicionar", methods=["POST"])
def adicionar():
    form = CarrinhoForm()

    if not form.validate_on_submit():
        flash("Não foi possível validar a solicitação. Tente novamente.", "danger")
        return redirect(url_for("main.index"))

    variacao_id = request.form.get("variacao_id", type=int)
    quantidade = converter_quantidade(request.form.get("quantidade"))

    if not variacao_id or quantidade is None:
        flash("Informe uma quantidade válida, com até três casas decimais.", "warning")
        return redirect(url_for("main.index"))

    consulta = (
        select(VariacaoProduto)
        .options(joinedload(VariacaoProduto.produto))
        .where(VariacaoProduto.id == variacao_id)
    )

    variacao = db.session.scalar(consulta)

    if (
        variacao is None
        or not variacao.ativo
        or variacao.produto is None
        or not variacao.produto.ativo
    ):
        flash("Este produto não está disponível no momento.", "warning")
        return redirect(url_for("main.index"))

    dados = session.get("carrinho", {})

    if not isinstance(dados, dict):
        dados = {}

    chave = str(variacao_id)

    quantidade_atual = converter_quantidade(
        dados.get(chave, "0.000")
    )

    if quantidade_atual is None:
        quantidade_atual = Decimal("0.000")

    nova_quantidade = quantidade_atual + quantidade

    dados[chave] = format(nova_quantidade, ".3f")
    session["carrinho"] = dados

    flash(
        f"{variacao.produto.nome} - {variacao.nome} adicionado ao carrinho.",
        "success"
    )

    return redirect(url_for("carrinho.visualizar"))


@carrinho_bp.route(
    "/atualizar/<int:variacao_id>",
    methods=["POST"]
)
def atualizar(variacao_id):
    form = CarrinhoForm()

    if not form.validate_on_submit():
        flash("Não foi possível validar a solicitação. Tente novamente.", "danger")
        return redirect(url_for("carrinho.visualizar"))

    dados = session.get("carrinho", {})

    chave = str(variacao_id)

    if not isinstance(dados, dict) or chave not in dados:
        flash("Item não encontrado no carrinho.", "warning")
        return redirect(url_for("carrinho.visualizar"))

    quantidade = converter_quantidade(request.form.get("quantidade"))

    if quantidade is None:
        flash("Informe uma quantidade válida.", "warning")
        return redirect(url_for("carrinho.visualizar"))

    dados[chave] = format(quantidade, ".3f")
    session["carrinho"] = dados

    flash("Quantidade atualizada com sucesso.", "success")

    return redirect(url_for("carrinho.visualizar"))


@carrinho_bp.route(
    "/remover/<int:variacao_id>",
    methods=["POST"]
)
def remover(variacao_id):
    form = CarrinhoForm()

    if not form.validate_on_submit():
        flash("Não foi possível validar a solicitação. Tente novamente.", "danger")
        return redirect(url_for("carrinho.visualizar"))

    dados = session.get("carrinho", {})

    if isinstance(dados, dict):
        dados.pop(str(variacao_id), None)
        session["carrinho"] = dados

    flash("Item removido do carrinho.", "success")

    return redirect(url_for("carrinho.visualizar"))

@carrinho_bp.route("/finalizar", methods=["GET", "POST"])
def finalizar():
    itens, total = obter_carrinho()

    if not itens:
        flash("Seu carrinho está vazio.", "warning")
        return redirect(url_for("main.index"))

    form = EncomendaForm()

    if form.validate_on_submit():
        try:
            encomenda = registrar_encomenda(
                nome=form.nome.data,
                telefone=form.telefone.data,
                observacoes=form.observacoes.data
            )

        except (SQLAlchemyError, ValueError):
            current_app.logger.exception(
                "Erro ao registrar encomenda."
            )

            flash(
                "Não foi possível registrar sua solicitação. "
                "Tente novamente.",
                "danger"
            )

        else:
            # Limpa o carrinho somente depois de salvar no banco.
            session.pop("carrinho", None)

            # Permite acesso à confirmação somente nesta sessão.
            session["ultima_encomenda_id"] = encomenda.id

            return redirect(
                url_for(
                    "carrinho.confirmacao",
                    encomenda_id=encomenda.id
                )
            )

    return render_template(
        "carrinho/finalizar.html",
        form=form,
        itens=itens,
        total=total
    )


@carrinho_bp.route("/confirmacao/<int:encomenda_id>")
def confirmacao(encomenda_id):

    if session.get("ultima_encomenda_id") != encomenda_id:
        abort(404)

    consulta = (
        select(Encomenda)
        .options(selectinload(Encomenda.itens))
        .where(Encomenda.id == encomenda_id)
    )

    encomenda = db.session.scalar(consulta)

    if encomenda is None:
        abort(404)

    return render_template(
        "carrinho/confirmacao.html",
        encomenda=encomenda
    )