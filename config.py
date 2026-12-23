import os
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

from dotenv import load_dotenv

load_dotenv()


def _sqlalchemy_database_uri():
    """Normaliza DATABASE_URL de Render/Heroku para SQLAlchemy + psycopg2."""
    uri = os.getenv("DATABASE_URL") or ""
    if uri.startswith("postgres://"):
        uri = "postgresql://" + uri[len("postgres://") :]

    parsed = urlparse(uri)
    host = (parsed.hostname or "").lower()
    if host and host not in ("localhost", "127.0.0.1"):
        query = parse_qs(parsed.query)
        if "sslmode" not in query:
            query["sslmode"] = ["require"]
            parsed = parsed._replace(query=urlencode(query, doseq=True))
            uri = urlunparse(parsed)
    return uri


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
