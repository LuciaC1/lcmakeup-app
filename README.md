# Glam Tracker (provisorio)

PWA mobile-first para gestionar inventario de maquillaje personal, looks guardados y, en una etapa futura, un chatbot con IA.

## Arquitectura del monorepo

```text
.
├── backend/            # API REST en Python 3.12 (FastAPI + SQLAlchemy 2.0 + Alembic)
├── frontend/           # PWA en React + Vite + TypeScript
├── docker-compose.yml  # PostgreSQL + Backend
├── Makefile            # Comandos comunes de desarrollo
├── AGENTS.md           # Guía de arquitectura y convenciones del proyecto
└── README.md
```

## Requisitos previos

- **Python** 3.12+
- **uv** (gestor de paquetes y entornos Python): [instalación](https://docs.astral.sh/uv/getting-started/installation/)
- **Node.js** 20+ y **npm**
- **Docker** y **Docker Compose**

## Cómo levantar el proyecto en local

### 1. Configurar variables de entorno

Copiá el archivo de ejemplo del backend y configurá tus valores locales:

```bash
cp backend/.env.example backend/.env
```

Variables importantes:
- `JWT_SECRET_KEY`: **obligatoria** (sin valor por defecto en el código; usá una clave de al menos 32 caracteres).
- `POSTGRES_PORT`: puerto externo de PostgreSQL en Docker (`5433` por defecto, para evitar conflictos con un PostgreSQL local en `5432`).
- `DATABASE_URL`: apuntando al puerto configurado (`localhost:5433` por defecto).

### 2. Instalar dependencias

Backend:

```bash
cd backend
uv sync
cd ..
```

Frontend:

```bash
cd frontend
npm install
cd ..
```

### 3. Levantar base de datos, backend y frontend

Con `make`:

```bash
make dev
```

O directamente sin `make`:

```bash
docker compose up -d --build
cd frontend && npm run dev
```

Esto levantará:
- **PostgreSQL** en `localhost:5433`
- **Backend API** en `http://localhost:8000` (healthcheck en `GET /health` y Swagger en `http://localhost:8000/docs`)
- **Frontend PWA** en `http://localhost:5173`

### 4. Ejecutar migraciones (Alembic)

Con PostgreSQL corriendo, aplicá las migraciones pendientes:

```bash
make migrate-up
```

*(o `cd backend && uv run alembic upgrade head`).*

Para revertir la última migración:

```bash
make migrate-down
```

## Endpoints disponibles (backend)

Todos los endpoints de productos requieren autenticación vía `Authorization: Bearer <token>` y operan únicamente sobre los recursos del usuario autenticado (responden `404` si un recurso pertenece a otro usuario).

### Salud
- `GET /health`: verifica que la API esté activa.

### Autenticación (`/api/v1/auth`)
- `POST /api/v1/auth/register`: registra un usuario (email normalizado a minúsculas; contraseña entre 8 caracteres y 72 bytes UTF-8).
- `POST /api/v1/auth/login`: valida credenciales y devuelve un JWT de acceso.
- `GET /api/v1/auth/me`: devuelve el usuario autenticado.

### Productos (`/api/v1/products`)
- `POST /api/v1/products`: crea un producto y calcula `expires_at` automáticamente (`opened_at + pao_months`).
- `GET /api/v1/products`: lista productos con filtros opcionales (`category`, `status`) y paginación (`limit` máx. 100, `offset`).
- `GET /api/v1/products/expiring?days=30`: lista productos próximos a vencer en los próximos `N` días, ordenados por fecha ascendente.
- `GET /api/v1/products/{id}`: detalle de un producto.
- `PATCH /api/v1/products/{id}`: actualización parcial con recálculo automático de `expires_at`.
- `DELETE /api/v1/products/{id}`: elimina el producto y su foto del disco si tiene.
- `POST /api/v1/products/{id}/photo`: sube o reemplaza la foto (`image/jpeg`, `image/png`, `image/webp`; máx. 5 MB; validada por `Content-Type` y *magic bytes*; servida en `/uploads/...`).

## Tests y calidad de código

Los tests del backend corren de forma aislada contra SQLite en memoria (`sqlite:///:memory:` por defecto, configurable con `TEST_DATABASE_URL`) y un directorio temporal para uploads: **no tocan la base de desarrollo ni requieren Docker levantado**.

```bash
# Desde backend/
uv run pytest -v
uv run ruff check .
uv run ruff format --check .
```

## Otros comandos útiles (`Makefile`)

- `make run`: ejecuta el backend en local con recarga automática (`uvicorn`).
- `make test`: ejecuta `pytest` en el backend y el build de TypeScript/Vite en el frontend.
- `make lint`: ejecuta `ruff check` + `ruff format --check` en el backend y el linter del frontend.
