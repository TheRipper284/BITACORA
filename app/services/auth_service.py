from dataclasses import dataclass

from werkzeug.security import check_password_hash, generate_password_hash

from app.models.usuario import Usuario
from app.repositories.usuario_repository import UsuarioRepository
from app.security.validators import validar_credenciales_login

MSG_CREDENCIALES_INVALIDAS = (
    "Correo electrónico o contraseña incorrecta."
)

_HASH_COMPARACION_FALSA = generate_password_hash("timing-mitigation-placeholder")


@dataclass(frozen=True)
class ResultadoLogin:
    exito: bool
    usuario: Usuario | None = None
    mensaje: str = MSG_CREDENCIALES_INVALIDAS


class AuthService:
    """
    Casos de uso de autenticación (Service Layer).
    Coordina validación, Repository y reglas de negocio.
    """

    def __init__(self, repositorio: UsuarioRepository | None = None):
        self._repositorio = repositorio or UsuarioRepository()

    def _verificar_password_seguro(
        self,
        usuario: Usuario | None,
        password: str,
    ) -> bool:
        if usuario is not None:
            return usuario.verificar_password(password)
        check_password_hash(_HASH_COMPARACION_FALSA, password)
        return False

    def autenticar_admin(
        self,
        identificador_raw: str,
        password_raw: str,
    ) -> ResultadoLogin:
        credenciales = validar_credenciales_login(
            identificador_raw,
            password_raw,
        )
        if credenciales is None:
            return ResultadoLogin(exito=False)

        identificador, password = credenciales
        usuario = self._repositorio.buscar_por_login(identificador)

        if not self._verificar_password_seguro(usuario, password):
            return ResultadoLogin(exito=False)

        if usuario is None or not usuario.activo or not usuario.es_admin():
            return ResultadoLogin(exito=False)

        return ResultadoLogin(exito=True, usuario=usuario, mensaje="")
