# Glam Tracker (provisorio)

PWA para gestionar inventario de maquillaje, looks guardados y, en una etapa futura, un chatbot con IA.

## Arquitectura del monorepo

```text
.
├── backend/            # API REST en Python 3.12 (FastAPI + SQLAlchemy 2.0 + Alembic)
├── frontend/           # PWA en React + Vite + TypeScript
├── docker-compose.yml  # PostgreSQL + Backend
├── Makefile            # Comandos comunes de desarrollo
└── README.md
```

## Requisitos previos

- **Python** 3.12+
- **uv** (gestor de paquetes y entornos Python): [instalación](https://docs.astral.sh/uv/getting-started/installation/)
- **Node.js** 20+ y **npm**
- **Docker** y **Docker Compose**

## Cómo levantar el proyecto en local

### 1. Configurar variables de entorno

Copiá el archivo de ejemplo del backend y ajustá los valores si es necesario:

```bash
cp backend/.env.example backend/.env
```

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

Con Docker + Vite dev server:

```bash
make dev
```

Esto levantará:
- **PostgreSQL** en `localhost:5432`
- **Backend API** en `http://localhost:8000` (verificable con `GET http://localhost:8000/health` o Swagger en `/docs`)
- **Frontend PWA** en `http://localhost:5173`

### 4. Ejecutar migraciones (Alembic)

Con PostgreSQL corriendo, aplicá la migración inicial:

```bash
make migrate-up
```

Para revertir la última migración:

```bash
make migrate-down
```

## Otros comandos útiles (`Makefile`)

- `make run`: ejecuta el backend en local con recarga automática (`uvicorn`).
- `make test`: ejecuta `pytest` en el backend y el build de TypeScript/Vite en el frontend.
- `make lint`: ejecuta `ruff check` + `ruff format --check` en el backend y el linter del frontend.
