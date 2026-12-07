from flask import Flask
from config import Config
from app.extensions import db, migrate, login_manager


def create_app(test_config=None):
    app = Flask(__name__)

    app.config.from_object(Config)

    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    login_manager.login_view = "auth.login"
    login_manager.login_message = (
        "Faça login para acessar esta área."
    )
    login_manager.login_message_category = "warning"
    login_manager.session_protection = "strong"

    from app.models import (
        Categoria,
        Produto,
        VariacaoProduto,
        Usuario
    )

    @login_manager.user_loader
    def carregar_usuario(user_id):
        try:
            return db.session.get(Usuario, int(user_id))
        except (TypeError, ValueError):
            return None

    from app.routes.main import main_bp
    from app.routes.auth import auth_bp
    from app.routes.admin import admin_bp
    from app.routes.carrinho import carrinho_bp

    app.register_blueprint(carrinho_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)

    return app