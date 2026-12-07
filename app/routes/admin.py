from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    abort,
    current_app,
    request
)

from flask_login import login_required

from sqlalchemy import select
from sqlalchemy.orm import joinedload, selectinload
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.models import Produto, Encomenda
from app.forms.auth_forms import LogoutForm
from app.forms.produto_forms import ImagemProdutoForm
from app.forms.encomenda_admin_forms import AtualizarStatusEncomendaForm

from app.services.imagem_service import (
    salvar_imagem_produto,
    remover_imagem_produto,
    ErroImagemProduto
)


admin_bp = Blueprint(
    "admin",
    __name__,
    url_prefix="/admin"
)


@admin_bp.route("/")
@login_required
def dashboard():

    return render_template(
        "admin/dashboard.html",
        logout_form=LogoutForm()
    )


@admin_bp.route("/produtos")
@login_required
def produtos():

    consulta = (
        select(Produto)
        .options(joinedload(Produto.categoria))
        .order_by(Produto.nome)
    )

    produtos = db.session.scalars(consulta).all()

    return render_template(
        "admin/produtos.html",
        produtos=produtos,
        imagem_form=ImagemProdutoForm(),
        logout_form=LogoutForm()
    )


@admin_bp.route(
    "/produtos/<int:produto_id>/imagem",
    methods=["POST"]
)
@login_required
def atualizar_imagem(produto_id):

    produto = db.session.get(Produto, produto_id)

    if produto is None:
        abort(404)

    form = ImagemProdutoForm()

    if not form.validate_on_submit():

        for erros in form.imagem.errors:
            flash(erros, "danger")

        return redirect(url_for("admin.produtos"))

    try:

        nova_imagem = salvar_imagem_produto(
            form.imagem.data
        )

    except ErroImagemProduto as erro:

        flash(str(erro), "danger")
        return redirect(url_for("admin.produtos"))

    imagem_antiga = produto.imagem

    try:

        produto.imagem = nova_imagem
        db.session.commit()

    except SQLAlchemyError:

        db.session.rollback()

        remover_imagem_produto(nova_imagem)

        current_app.logger.exception(
            "Erro ao atualizar imagem do produto."
        )

        flash(
            "Não foi possível atualizar a imagem.",
            "danger"
        )

        return redirect(url_for("admin.produtos"))

    # Remove a imagem anterior somente depois
    # de confirmar a gravação no banco.
    if imagem_antiga:
        remover_imagem_produto(imagem_antiga)

    flash(
        "Fotografia do produto atualizada com sucesso!",
        "success"
    )

    return redirect(url_for("admin.produtos"))

# Status apresentados na interface administrativa.
STATUS_LABELS = {
    "recebida": "Recebida",
    "em_preparacao": "Em preparação",
    "pronta": "Pronta para retirada",
    "concluida": "Concluída",
    "cancelada": "Cancelada"
}


@admin_bp.route("/encomendas")
@login_required
def encomendas():

    consulta = (
        select(Encomenda)
        .options(selectinload(Encomenda.itens))
        .order_by(
            Encomenda.criado_em.desc(),
            Encomenda.id.desc()
        )
    )

    encomendas = db.session.scalars(consulta).all()

    return render_template(
        "admin/encomendas.html",
        encomendas=encomendas,
        status_labels=STATUS_LABELS
    )


@admin_bp.route("/encomendas/<int:encomenda_id>")
@login_required
def detalhe_encomenda(encomenda_id):

    consulta = (
        select(Encomenda)
        .options(selectinload(Encomenda.itens))
        .where(Encomenda.id == encomenda_id)
    )

    encomenda = db.session.scalar(consulta)

    if encomenda is None:
        abort(404)

    form = AtualizarStatusEncomendaForm()

    if request.method == "GET":
        form.status.data = encomenda.status

    return render_template(
        "admin/encomenda_detalhe.html",
        encomenda=encomenda,
        form=form,
        status_labels=STATUS_LABELS
    )


@admin_bp.route(
    "/encomendas/<int:encomenda_id>/status",
    methods=["POST"]
)
@login_required
def atualizar_status_encomenda(encomenda_id):

    encomenda = db.session.get(Encomenda, encomenda_id)

    if encomenda is None:
        abort(404)

    form = AtualizarStatusEncomendaForm()

    if not form.validate_on_submit():
        flash(
            "Não foi possível validar o novo status.",
            "danger"
        )
        return redirect(
            url_for(
                "admin.detalhe_encomenda",
                encomenda_id=encomenda_id
            )
        )

    encomenda.status = form.status.data

    try:
        db.session.commit()

    except SQLAlchemyError:

        db.session.rollback()

        current_app.logger.exception(
            "Erro ao atualizar status da encomenda."
        )

        flash(
            "Não foi possível atualizar o status da encomenda.",
            "danger"
        )

        return redirect(
            url_for(
                "admin.detalhe_encomenda",
                encomenda_id=encomenda_id
            )
        )

    flash(
        "Status da encomenda atualizado com sucesso!",
        "success"
    )

    return redirect(
        url_for(
            "admin.detalhe_encomenda",
            encomenda_id=encomenda_id
        )
    )
