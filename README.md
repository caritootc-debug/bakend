# NOVARO'S – Backend

API REST del sistema NOVARO'S (FastAPI + SQLAlchemy + PyMySQL + Alembic + Pydantic Settings).

## Estructura

```
backend/
├── app/
│   ├── main.py                  # create_application(), routers
│   ├── core/                    # config.py (Settings), exceptions.py
│   ├── api/                     # health.py y v1/router.py
│   ├── infrastructure/database/ # base.py, connection.py, session.py
│   ├── domain/                  # capas de dominio (reservadas para fases siguientes)
│   ├── models/                  # 21 modelos ORM del DER
│   ├── schemas/                 # esquemas Pydantic (fases siguientes)
│   └── services/                # lógica de negocio (fases siguientes)
├── migrations/                  # Alembic (env.py, script.py.mako, versions/)
├── scripts/
└── tests/
```

## Puesta en marcha

1. Crear la base de datos en MySQL Workbench:

   ```sql
   CREATE DATABASE novaros_db
   CHARACTER SET utf8mb4
   COLLATE utf8mb4_unicode_ci;
   ```

2. Copiar `.env.example` a `.env` y reemplazar usuario, contraseña y host en `DATABASE_URL`.
3. Crear y activar el entorno virtual e instalar dependencias:

   ```bash
   python -m venv .venv
   source .venv/bin/activate        # Windows (Git Bash): source .venv/Scripts/activate
   pip install -r requirements.txt
   ```

4. Generar y aplicar la primera migración:

   ```bash
   alembic revision --autogenerate -m "crear tablas iniciales"
   alembic upgrade head
   alembic current
   ```

5. Ejecutar el servidor y las pruebas:

   ```bash
   uvicorn app.main:app --reload
   pytest tests -v
   ```

| Recurso | URL |
|---|---|
| API | http://127.0.0.1:8000 |
| Documentación | http://127.0.0.1:8000/docs |
| Estado del servidor | http://127.0.0.1:8000/health |
| Estado de MySQL | http://127.0.0.1:8000/health/ready |

## Importante
- `.env` contiene credenciales: **no se sube a Git** (está en `.gitignore`).
- Cada vez que se agregue o cambie un modelo: importarlo en `app/models/__init__.py` y en
  `migrations/env.py`, y luego generar una nueva migración.

---

## Avance 30 % – Autenticación y módulos

Desde el 30 % el repositorio **ya incluye las migraciones** (`3f9a1c5d7b21` → `8c4e2a6f9d03`).
Para una base nueva **no** se ejecuta `alembic revision --autogenerate`; basta con:

```bash
alembic upgrade head
alembic current
```

Variables nuevas en `.env` (ver `.env.example`):

| Variable | Valor | Uso |
|---|---|---|
| `SECRET_KEY` | mínimo 32 caracteres aleatorios | firma de los JWT |
| `ALGORITHM` | `HS256` | algoritmo del JWT |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `120` | vencimiento absoluto del token |
| `SESSION_INACTIVITY_MINUTES` | `30` | cierre de sesión por inactividad |

Generar una clave: `python -c "import secrets; print(secrets.token_urlsafe(48))"`

Crear el primer administrador (una sola vez):

```bash
python -m scripts.create_super_admin
```

Flujo de autenticación: `POST /api/v1/auth/login` → usar `Authorization: Bearer <token>` →
`GET /api/v1/auth/me` → `POST /api/v1/auth/logout` (revoca la sesión en `user_sessions`).
Todos los demás endpoints exigen token y devuelven 401 sin él.
