import re

LOGIN_IDENTIFICADOR_RE = re.compile(r"^[a-zA-Z0-9@._+\-]+$")
EMAIL_RE = re.compile(
    r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
)
NOMBRE_USUARIO_RE = re.compile(r"^[a-zA-Z0-9@._+\-]{3,50}$")

MAX_LOGIN_IDENTIFICADOR = 254
MAX_PASSWORD_LOGIN = 128
MAX_NOMBRE = 150


def limpiar_cadena(valor: str, *, max_len: int) -> str:
    if not isinstance(valor, str):
        return ""
    return valor.strip()[:max_len]


def normalizar_identificador_login(raw: str) -> str | None:
    """Sanitiza el identificador de login (correo o usuario)."""
    identificador = limpiar_cadena(raw, max_len=MAX_LOGIN_IDENTIFICADOR)
    if len(identificador) < 3:
        return None
    if not LOGIN_IDENTIFICADOR_RE.fullmatch(identificador):
        return None
    if "@" in identificador:
        identificador = identificador.lower()
        if not EMAIL_RE.fullmatch(identificador):
            return None
    return identificador


def normalizar_password_login(raw: str) -> str | None:
    if not isinstance(raw, str):
        return None
    if not raw or len(raw) > MAX_PASSWORD_LOGIN:
        return None
    if "\x00" in raw:
        return None
    return raw


def validar_credenciales_login(
    identificador_raw: str,
    password_raw: str,
) -> tuple[str, str] | None:
    identificador = normalizar_identificador_login(identificador_raw)
    password = normalizar_password_login(password_raw)
    if identificador is None or password is None:
        return None
    return identificador, password


def validar_nombre_usuario(nombre_raw: str) -> str:
    nombre = limpiar_cadena(nombre_raw, max_len=MAX_NOMBRE)
    if not nombre:
        raise ValueError("Nombre inválido.")
    return nombre


def validar_login_admin(usuario_raw: str) -> str:
    usuario = normalizar_identificador_login(usuario_raw)
    if usuario is None:
        raise ValueError("Correo electrónico o usuario inválido.")
    if "@" not in usuario and not NOMBRE_USUARIO_RE.fullmatch(usuario):
        raise ValueError("Correo electrónico o usuario inválido.")
    return usuario


def validar_password_nueva(password_raw: str) -> str:
    password = normalizar_password_login(password_raw)
    if password is None or len(password) < 8:
        raise ValueError("La contraseña debe tener al menos 8 caracteres.")
    return password
