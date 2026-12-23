import os
import socket
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

from dotenv import load_dotenv

load_dotenv()

# Host interno de Render (dpg-xxxx-a) solo resuelve en la misma región.
# Si el web service y Postgres no comparten red privada, hay que usar el FQDN.
_RENDER_PG_REGIONS = (
    "oregon",
    "ohio",
    "virginia",
    "frankfurt",
    "singapore",
)


def _normalize_scheme(uri: str) -> str:
    if uri.startswith("postgres://"):
        return "postgresql://" + uri[len("postgres://") :]
    return uri


def _replace_hostname(uri: str, new_host: str) -> str:
    parsed = urlparse(uri)
    old_host = parsed.hostname
    if not old_host:
        return uri
    old_hostport = f"{old_host}:{parsed.port}" if parsed.port else old_host
    new_hostport = f"{new_host}:{parsed.port}" if parsed.port else new_host
    netloc = parsed.netloc
    if netloc.endswith(old_hostport):
        netloc = netloc[: -len(old_hostport)] + new_hostport
    else:
        netloc = netloc.replace(old_host, new_host, 1)
    return urlunparse(parsed._replace(netloc=netloc))


def _host_resolves(host: str) -> bool:
    try:
        socket.getaddrinfo(host, 5432)
        return True
    except OSError:
        return False


def _expand_render_internal_host(uri: str) -> str:
    parsed = urlparse(uri)
    host = parsed.hostname or ""
    if not host.startswith("dpg-") or "." in host:
        return uri

    if _host_resolves(host):
        return uri

    explicit = os.getenv("DATABASE_EXTERNAL_URL")
    if explicit:
        return _normalize_scheme(explicit)

    region = (
        os.getenv("RENDER_POSTGRES_REGION")
        or os.getenv("RENDER_REGION")
        or ""
    ).strip().lower()
    candidates = []
    if region:
        candidates.append(region)
    candidates.extend(r for r in _RENDER_PG_REGIONS if r != region)

    for candidate in candidates:
        fqdn = f"{host}.{candidate}-postgres.render.com"
        if _host_resolves(fqdn):
            return _replace_hostname(uri, fqdn)

    # Último recurso: Oregon es la región por defecto de muchos servicios.
    return _replace_hostname(uri, f"{host}.oregon-postgres.render.com")


def _ensure_sslmode(uri: str) -> str:
    parsed = urlparse(uri)
    host = (parsed.hostname or "").lower()
    if not host or host in ("localhost", "127.0.0.1"):
        return uri
    query = parse_qs(parsed.query)
    if "sslmode" not in query:
        query["sslmode"] = ["require"]
        parsed = parsed._replace(query=urlencode(query, doseq=True))
        uri = urlunparse(parsed)
    return uri


def _sqlalchemy_database_uri():
    """Normaliza DATABASE_URL de Render/Heroku para SQLAlchemy + psycopg2."""
    uri = os.getenv("DATABASE_URL") or ""
    if not uri:
        return uri
    uri = _normalize_scheme(uri)
    uri = _expand_render_internal_host(uri)
    return _ensure_sslmode(uri)


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")
    SQLALCHEMY_DATABASE_URI = _sqlalchemy_database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # Render (y Postgres en la nube) cierra conexiones idle. pool_pre_ping
    # evita reutilizar sockets muertos; recycle recicla antes del timeout.
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "pool_recycle": 280,
    }
    WTF_CSRF_ENABLED = True

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    REMEMBER_COOKIE_HTTPONLY = True

    RATELIMIT_STORAGE_URI = os.getenv("RATELIMIT_STORAGE_URI", "memory://")
    LOGIN_RATE_LIMIT = os.getenv("LOGIN_RATE_LIMIT", "5 per 15 minutes")
