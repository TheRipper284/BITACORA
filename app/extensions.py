from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.session_protection = "strong"

limiter = Limiter(
    key_func=get_remote_address,
    default_limits=[],
)


@login_manager.user_loader
def cargar_usuario(usuario_id):
    from app.models.usuario import Usuario

    return db.session.get(Usuario, int(usuario_id))
