from sqlalchemy import func

from app.extensions import db
from app.models.usuario import Usuario


class UsuarioRepository:
    """Acceso a datos de usuarios (Repository). Consultas parametrizadas vía ORM."""

    def buscar_por_login(self, identificador: str) -> Usuario | None:
        if "@" in identificador:
            return (
                Usuario.query.filter(
                    func.lower(Usuario.usuario) == identificador.lower()
                ).first()
            )
        return Usuario.query.filter_by(usuario=identificador).first()

    def buscar_por_nombre_usuario(self, usuario: str) -> Usuario | None:
        return Usuario.query.filter_by(usuario=usuario).first()

    def listar_ordenados(self) -> list[Usuario]:
        return (
            Usuario.query.order_by(
                Usuario.activo.desc(),
                Usuario.usuario,
            ).all()
        )

    def obtener_por_id(self, usuario_id: int) -> Usuario | None:
        return db.session.get(Usuario, usuario_id)

    def agregar(self, usuario: Usuario) -> None:
        db.session.add(usuario)

    def guardar(self) -> None:
        db.session.commit()
