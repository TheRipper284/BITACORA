from app import create_app
from app.extensions import db
from app.models.usuario import Usuario

ADMIN_LOGIN = "admin@bitacora.local"
ADMIN_PASSWORD = "Admin123!"

app = create_app()

with app.app_context():
    usuario = Usuario.query.filter_by(usuario=ADMIN_LOGIN).first()

    if usuario:
        print(f"El administrador {ADMIN_LOGIN} ya existe.")
    else:
        legacy = Usuario.query.filter_by(usuario="admin").first()
        if legacy:
            legacy.usuario = ADMIN_LOGIN
            db.session.commit()
            print(f"Cuenta legacy 'admin' actualizada a {ADMIN_LOGIN}.")
        else:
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
