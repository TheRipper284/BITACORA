from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from app.auth.decorators import admin_required
from app.extensions import limiter
from app.services.auth_service import AuthService, MSG_CREDENCIALES_INVALIDAS

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")
_auth_service = AuthService()

__all__ = ["auth_bp", "admin_required"]


def _destino_tras_login():
    if current_user.es_admin():
        return url_for("bitacora.consultar")
    return url_for("bitacora.index")


def _login_rate_limit():
    from flask import current_app

    return current_app.config["LOGIN_RATE_LIMIT"]


@auth_bp.route("/login", methods=["GET", "POST"])
@limiter.limit(_login_rate_limit, methods=["POST"])
def login():
    if current_user.is_authenticated:
        return redirect(_destino_tras_login())

    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")

        resultado = _auth_service.autenticar_admin(email, password)

        if not resultado.exito:
            flash(resultado.mensaje or MSG_CREDENCIALES_INVALIDAS, "error")
            return render_template("auth/login.html")

        login_user(resultado.usuario)
        return redirect(_destino_tras_login())

    return render_template("auth/login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("bitacora.index"))
