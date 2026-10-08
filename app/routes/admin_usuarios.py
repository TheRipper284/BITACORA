from flask import flash, redirect, render_template, request, url_for
from flask_login import current_user

from app.auth.decorators import admin_required
from app.extensions import db
from app.models.usuario import Usuario
from app.repositories.usuario_repository import UsuarioRepository
from app.routes.admin import admin_bp
from app.security.validators import (
    validar_login_admin,
    validar_nombre_usuario,
    validar_password_nueva,
)

_repo = UsuarioRepository()


def _redirect_usuarios():
    return redirect(url_for("admin.usuarios"))


@admin_bp.route("/usuarios")
@admin_required
def usuarios():
    lista = _repo.listar_ordenados()
    return render_template("admin/usuarios.html", usuarios=lista)


@admin_bp.route("/usuarios/agregar", methods=["POST"])
@admin_required
def agregar_usuario():
    try:
        nombre = validar_nombre_usuario(request.form.get("nombre", ""))
        usuario = validar_login_admin(request.form.get("usuario", ""))
        password = validar_password_nueva(request.form.get("password", ""))
        rol = request.form.get("rol", "").strip().upper()

        if rol != "ADMIN":
            raise ValueError("Rol inválido.")

        if _repo.buscar_por_nombre_usuario(usuario):
            raise ValueError("Ese correo o usuario ya existe.")

        nuevo = Usuario(
            nombre=nombre,
            usuario=usuario,
            rol=rol,
            activo=True,
        )
        nuevo.establecer_password(password)
        _repo.agregar(nuevo)
        _repo.guardar()
        flash("Usuario creado correctamente.", "success")
    except ValueError as error:
        db.session.rollback()
        flash(str(error), "error")
    except Exception:
        db.session.rollback()
        flash("No fue posible crear el usuario.", "error")
    return _redirect_usuarios()


@admin_bp.route("/usuarios/<int:usuario_id>/toggle", methods=["POST"])
@admin_required
def toggle_usuario(usuario_id):
    usuario = _repo.obtener_por_id(usuario_id)
    if not usuario:
        flash("El usuario no existe.", "error")
        return _redirect_usuarios()
    if usuario.id == current_user.id:
        flash("No puedes desactivar tu propia cuenta.", "error")
        return _redirect_usuarios()
    usuario.activo = not usuario.activo
    _repo.guardar()
    flash("Estado de usuario actualizado.", "success")
    return _redirect_usuarios()


@admin_bp.route("/usuarios/<int:usuario_id>/password", methods=["POST"])
@admin_required
def restablecer_password(usuario_id):
    try:
        password = validar_password_nueva(request.form.get("password", ""))
        usuario = _repo.obtener_por_id(usuario_id)
        if not usuario:
            raise ValueError("El usuario no existe.")
        usuario.establecer_password(password)
        _repo.guardar()
        flash("Contraseña actualizada.", "success")
    except ValueError as error:
        db.session.rollback()
        flash(str(error), "error")
    except Exception:
        db.session.rollback()
        flash("No fue posible actualizar la contraseña.", "error")
    return _redirect_usuarios()
