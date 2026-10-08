# Bitácora de acceso

Aplicación web en **Flask** para registrar entradas y salidas de personal en instalaciones (naves y áreas), con consulta, edición y reportes mensuales en Excel para administradores.

## Roles de uso

| Quién | Acceso | Requiere login |
| --- | --- | --- |
| Personal de registro (registrador) | **Personas dentro** (registrar salida) y **Registrar** (nueva entrada) | No |
| Administrador | Consultar, editar registros, auditores, usuarios, catálogos y exportar Excel | Sí |

En la barra superior, el enlace **Administración** lleva al login solo para cuentas con rol `ADMIN`.

## Stack

- Python 3.11+ (probado con 3.13)
- PostgreSQL
- Flask, Flask-Login, Flask-Migrate, Flask-SQLAlchemy, Flask-WTF, Flask-Limiter
- openpyxl (exportación Excel)
- psycopg2-binary (driver PostgreSQL)

## Requisitos previos

- Python 3.11 o superior
- PostgreSQL en ejecución
- Git (opcional)

## Instalación

### 1. Clonar o copiar el proyecto

```bash
cd Bitacora
```

### 2. Entorno virtual y dependencias

```bash
python -m venv venv
```

En Windows (PowerShell):

```powershell
.\venv\Scripts\Activate.ps1
```

En Windows (Git Bash) o Linux/macOS:

```bash
source venv/Scripts/activate   # Windows Git Bash
# source venv/bin/activate     # Linux/macOS
```

```bash
pip install -r requirements.txt
```

> **Windows:** `requirements.txt` debe estar guardado en **UTF-8**. Si `pip` muestra un error con `\x00` entre letras (por ejemplo `F\x00l\x00a\x00s\x00k`), el archivo quedó en UTF-16 (común con Bloc de notas al elegir “Unicode”). Vuelve a guardarlo como UTF-8 en Cursor/VS Code (barra inferior → codificación) o regenera el archivo con Python:
>
> ```bash
> python -c "open('requirements.txt','w',encoding='utf-8').write(open('requirements.txt',encoding='utf-16').read())"
> ```
>
> (Solo si el archivo sigue en UTF-16; si ya es UTF-8, no hace falta.)

### 3. Base de datos y variables de entorno

Crea la base en PostgreSQL:

```sql
CREATE DATABASE bitacora;
```

Copia el archivo de ejemplo y edítalo:

```bash
cp .env.example .env          # Linux/macOS / Git Bash
copy .env.example .env        # Windows CMD
```

| Variable | Obligatoria | Descripción |
| --- | --- | --- |
| `SECRET_KEY` | Sí | Clave secreta de Flask. Sin ella la app no arranca. |
| `DATABASE_URL` | Sí | URI PostgreSQL, p. ej. `postgresql://usuario:password@localhost:5432/bitacora` |
| `LOGIN_RATE_LIMIT` | No | Límite de intentos de login (por defecto `5 per 15 minutes`) |
| `RATELIMIT_STORAGE_URI` | No | Almacén del rate limit (`memory://` en desarrollo; **Redis** en producción con varios workers) |

### 4. Migraciones y datos iniciales

Con el entorno virtual activo y `.env` configurado:

```bash
flask --app run.py db upgrade
python -m app.seed
python -m app.create_admin
```

- `app.seed`: catálogos iniciales (empresa, naves, áreas, tipos de personal y requerimiento).
- `app.create_admin`: cuenta administradora `admin@bitacora.local` / `Admin123!` (o migración de la cuenta legacy `admin`).

Opcional (datos de prueba de personal y auditores):

```bash
python -m app.seed_personal
```

Cambia la contraseña del administrador después del primer acceso en **Admin → Usuarios administradores**.

### 5. Ejecutar la aplicación

```bash
python run.py
```

Abre en el navegador: [http://127.0.0.1:5000](http://127.0.0.1:5000)

| Ruta | Descripción |
| --- | --- |
| `/` | Redirige a personas dentro |
| `/bitacora/` | Personas actualmente dentro (salidas) |
| `/bitacora/registrar` | Nueva entrada |
| `/auth/login` | Login administrador |
| `/bitacora/consultar` | Consulta de registros (admin) |
| `/admin/` | Panel de administración |
| `/admin/auditores` | Gestión de auditores |
| `/admin/usuarios` | Usuarios administradores |
| `/admin/catalogos` | Naves, áreas, empresas y tipos |
| `/reportes/exportar` | Descarga Excel (mes y año por query string) |

## Comandos útiles

```bash
# Nueva migración tras cambiar modelos
flask --app run.py db migrate -m "descripcion"
flask --app run.py db upgrade

# Servidor en red local (host 0.0.0.0, puerto 5000 en run.py)
python run.py
```

## Estructura y arquitectura

Variante **en capas** inspirada en [Repository](https://refactoring.guru/es/design-patterns/repository) y **Service Layer**:

| Capa | Carpeta | Responsabilidad |
| --- | --- | --- |
| Presentación | `app/routes/`, `app/templates/` | HTTP, formularios, respuestas |
| Servicios | `app/services/` | Reglas de negocio (auth, bitácora, reportes) |
| Repositorios | `app/repositories/` | Acceso a datos con SQLAlchemy |
| Dominio | `app/models/` | Entidades y persistencia |
| Seguridad | `app/security/` | Validación y saneamiento de entradas |

Las rutas delegan autenticación en `AuthService` y persistencia de usuarios en `UsuarioRepository`; la lógica de bitácora vive en `BitacoraService`.

## Seguridad (login administrador)

- Contraseñas con **hash** (`werkzeug.security`, columna `password_hash`).
- Entradas de login **validadas y acotadas** (longitud, caracteres permitidos, correo).
- Mensaje genérico ante fallo: *Correo electrónico o contraseña incorrecta*.
- **Rate limiting** en POST `/auth/login` (`LOGIN_RATE_LIMIT`).
- **CSRF** (Flask-WTF), cookies de sesión `HttpOnly`, protección de sesión Flask-Login `strong`.

## Seguridad en producción

- Usa `SECRET_KEY` fuerte y no subas `.env` al repositorio.
- Configura `RATELIMIT_STORAGE_URI` con **Redis** si hay varios procesos/workers.
- Desactiva `debug=True` en `run.py` o despliega con un servidor WSGI (Gunicorn, Waitress, etc.).
- Restringe el acceso a PostgreSQL y usa HTTPS detrás de un proxy inverso.

## Solución de problemas

| Síntoma | Causa probable | Qué hacer |
| --- | --- | --- |
| `Invalid requirement: 'F\x00l\x00a\x00s\x00k...'` | `requirements.txt` en UTF-16 | Guardar como UTF-8 (ver sección 2) |
| `SECRET_KEY no está configurada` | Falta `.env` o `SECRET_KEY` vacía | Copiar `.env.example` y definir la clave |
| Error de conexión a la base | PostgreSQL apagado o `DATABASE_URL` incorrecta | Verificar servicio y credenciales |
| `flask db upgrade` falla | Base no creada o URI errónea | Crear `bitacora` en PostgreSQL y revisar `.env` |
