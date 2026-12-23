from flask import Flask, flash, redirect, render_template, url_for
from flask_wtf import CSRFProtect

from config import Config
from app.extensions import db, limiter, login_manager, migrate

csrf = CSRFProtect()


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    if not app.config.get("SECRET_KEY"):
        raise RuntimeError(
            "SECRET_KEY no está configurada. Defínela en el archivo .env"
        )

    if not app.config.get("SQLALCHEMY_DATABASE_URI"):
        raise RuntimeError(
            "DATABASE_URL no está configurada. Defínela en el archivo .env"
        )

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    limiter.init_app(app)
    csrf.init_app(app)

    @app.teardown_request
    def rollback_sesion_si_falla(exc):
        if exc is not None:
            db.session.rollback()

    from app.template_filters import hora_24

    app.add_template_filter(hora_24, "hora24")

    from app import models  # noqa: F401

    from app.routes.auth import auth_bp
    from app.routes.bitacora import bitacora_bp
    from app.routes.admin import admin_bp
    from app.routes.reportes import reportes_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(bitacora_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(reportes_bp)

    @app.route("/")
    def root():
        return redirect(url_for("bitacora.index"))

    @app.errorhandler(403)
    def acceso_denegado(error):
        return render_template("403.html"), 403

    @app.errorhandler(404)
    def pagina_no_encontrada(error):
        return render_template("404.html"), 404

    @app.errorhandler(429)
    def demasiados_intentos(error):
        flash(
            "Demasiados intentos de inicio de sesión. "
            "Espera unos minutos e inténtalo de nuevo.",
            "error",
        )
        return render_template("auth/login.html"), 429

    return app
