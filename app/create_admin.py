import argparse
from urllib.parse import urlparse

from app import create_app
from app.extensions import db
from app.models.usuario import Usuario

ADMIN_LOGIN = "admin@bitacora.local"
ADMIN_PASSWORD = "Admin123!"


def _db_host_hint(uri: str) -> str:
    if not uri:
        return "(sin DATABASE_URL)"
    normalizada = uri.replace("postgres://", "postgresql://", 1)
    host = urlparse(normalizada).hostname
    return host or "(host no reconocido)"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Crear o restablecer el administrador inicial.",
    )
    parser.add_argument(
        "--reset-password",
        action="store_true",
        help="Restablece la contraseña predeterminada si la cuenta ya existe.",
    )
    args = parser.parse_args()

    app = create_app()
    with app.app_context():
        hint = _db_host_hint(app.config.get("SQLALCHEMY_DATABASE_URI", ""))
        print(f"Base de datos (host): {hint}")

        usuario = Usuario.query.filter_by(usuario=ADMIN_LOGIN).first()

        if usuario:
            if args.reset_password:
                usuario.establecer_password(ADMIN_PASSWORD)
                usuario.activo = True
                usuario.rol = "ADMIN"
                db.session.commit()
                print(f"Contraseña restablecida: {ADMIN_LOGIN} / {ADMIN_PASSWORD}")
            else:
                print(f"El administrador {ADMIN_LOGIN} ya existe.")
                print(
                    "Usa: python -m app.create_admin --reset-password "
                    "para restablecer la contraseña predeterminada."
                )
            return

        legacy = Usuario.query.filter_by(usuario="admin").first()
        if legacy:
            legacy.usuario = ADMIN_LOGIN
            if args.reset_password:
                legacy.establecer_password(ADMIN_PASSWORD)
            db.session.commit()
            print(f"Cuenta legacy 'admin' actualizada a {ADMIN_LOGIN}.")
            if args.reset_password:
                print(f"Contraseña: {ADMIN_PASSWORD}")
            return

        admin = Usuario(
            nombre="Administrador",
            usuario=ADMIN_LOGIN,
            rol="ADMIN",
            activo=True,
        )
        admin.establecer_password(ADMIN_PASSWORD)
        db.session.add(admin)
        db.session.commit()
        print(f"Administrador creado: {ADMIN_LOGIN} / {ADMIN_PASSWORD}")


if __name__ == "__main__":
    main()
