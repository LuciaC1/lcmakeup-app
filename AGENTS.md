# AGENTS.md

Guía para asistentes de IA que trabajen en este repositorio. Leela completa antes de modificar código.

## Proyecto

Lux (repo `lcmakeup-app`): PWA mobile-first para gestionar maquillaje personal (inventario de productos, looks guardados y, en una fase posterior, un chatbot con IA). Monorepo con backend en Python y frontend en React.

## Stack

- Backend: Python 3.12, FastAPI, SQLAlchemy 2.0, Alembic, Pydantic v2, PostgreSQL, JWT, gestión de dependencias con `uv`.
- Frontend: React + Vite + TypeScript, `vite-plugin-pwa`, `react-router`.
- Infra: Docker Compose (PostgreSQL + backend), Makefile.

## Estructura y capas (backend)

Dependencias en una sola dirección: `api/routes` -> `services` -> `repositories` -> `models`.

- `app/api/routes/`: solo HTTP (request/response, códigos de estado). Sin lógica de negocio ni acceso directo a la sesión de base de datos.
- `app/services/`: lógica de negocio.
- `app/repositories/`: único lugar que consulta la base de datos.
- `app/models/`: modelos SQLAlchemy. `app/schemas/`: esquemas Pydantic.
- `app/core/`: configuración, seguridad, excepciones.

No cambies esta arquitectura ni muevas archivos entre capas sin preguntar.

## Frontend y diseño

- Sistema visual **Cristal Plateado** en CSS puro (`frontend/src/index.css` con tokens `--lux-*` y fuentes `Cormorant Garamond` + `Jost`). No instales Tailwind ni librerías de UI sin preguntar.
- Assets de Figma: guardalos siempre en local dentro de `frontend/public/`; nunca dejes URLs temporales de Figma en el código.
- Rutas relativas: usá siempre `/api/...`, `/health` y `/uploads/...` aprovechando el proxy de `frontend/vite.config.ts` (nunca hardcodees `http://localhost:8000`).
- Alcance MVP: la barra inferior (`BottomNav`) tiene 2 pestañas (`Mi Neceser` y `Perfil`); `Looks` y el modelo de ML/IA quedan para etapas posteriores.

## Comandos

- Levantar todo: `make dev` (o `docker compose up -d --build`)
- Tests: `make test` (equivale a `uv run pytest` dentro del backend)
- Lint y formato: `make lint` (`uv run ruff check .` y `uv run ruff format --check .`)
- Migraciones: `make migrate-up` / `make migrate-down`
- Frontend: `npm run dev` dentro de `frontend/` (o `npx vite --host` para probar en el celular por Wi-Fi)

Antes de dar una tarea por terminada, tienen que pasar los tests y `ruff` en el backend, y si tocaste el frontend también `npm run lint` (`tsc -b --noEmit`) y `npm run build`. Si algo falla, decímelo en lugar de ocultarlo o desactivar la regla.

## Reglas de base de datos

- NUNCA edites una migración ya existente (por ejemplo `0001_init_schema.py`). Todo cambio de esquema va en una migración nueva generada con Alembic.
- Los enums `ProductCategory` y `ProductStatus` (`app/models/enums.py`) tienen constraints `CHECK` en PostgreSQL (`0002_add_product_enums.py`). Si agregás, renombrás o quitás valores, generá una migración nueva de Alembic (y actualizá `frontend/src/types/models.ts`).
- Los ids son UUID. Las foreign keys hacia `users` llevan `ON DELETE CASCADE`.
- PostgreSQL en Docker se publica en `POSTGRES_PORT` (`5433` por defecto, para evitar conflictos con `5432` local).
- No uses SQL crudo si SQLAlchemy lo resuelve.

## Seguridad

- Cada recurso pertenece a un usuario. Todo acceso a productos y looks (listado, detalle, actualización y borrado) se filtra por `user_id` en el repositorio. Si el recurso es de otra persona, respondé 404 (no 403).
- Nunca devuelvas `password_hash` en una respuesta. Las contraseñas tienen mínimo 8 caracteres y máximo 72 bytes UTF-8 (límite de bcrypt).
- No hardcodees secretos (`JWT_SECRET_KEY` es obligatorio desde entorno/`.env`, sin default en `config.py`). No leas, modifiques ni muestres `.env`; si hace falta una variable nueva, agregala a `.env.example`.
- Archivos subidos: solo jpeg/png/webp validados por `Content-Type` y *magic bytes* reales, máximo 5 MB cortando la lectura por chunks, nombre generado con uuid (nunca el original) y borrado del disco al reemplazar o eliminar el recurso.

## Convenciones de código

- Código (variables, funciones, clases) en inglés; comentarios, README y mensajes de commit en español.
- Type hints en todo el backend; TypeScript estricto en el frontend.
- Errores con excepciones propias traducidas a respuestas HTTP. Sin `except:` vacíos.
- Los tipos de `frontend/src/types/models.ts` deben reflejar los esquemas del backend. Si cambiás uno, actualizá el otro.

## Tests

- Todo endpoint nuevo lleva tests, incluyendo el caso de acceso a recursos de otro usuario.
- Los tests usan una base de datos aislada (`sqlite:///:memory:` por defecto, configurable con `TEST_DATABASE_URL`) y `tmp_path` para uploads; nunca tocan la base de desarrollo ni requieren Docker levantado.

## Preguntame antes de

- Agregar o cambiar dependencias (backend o frontend).
- Modificar `docker-compose.yml`, `Dockerfile`, `Makefile` o la configuración de `ruff`, `pytest` o Vite.
- Cambiar la estructura de carpetas o renombrar archivos.
- Borrar archivos o tests.

## Nunca

- Tocar `.env`, volúmenes de Docker ni datos de la base de desarrollo.
- Ejecutar comandos destructivos (`docker compose down -v`, `git reset --hard`, `git push --force`, borrar tablas).
- Hacer commits o push por tu cuenta.
- Implementar cosas fuera de lo pedido (por ejemplo el chatbot o el perfil de belleza antes de que lo pida).

## Forma de trabajo

- Hacé el cambio mínimo que resuelve la tarea; no refactorices código que no tiene que ver.
- Si algo del pedido es ambiguo o choca con estas reglas, preguntá antes de avanzar.
- Al terminar, resumí qué archivos tocaste y cómo verificar el resultado.