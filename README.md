# API de Proyectos y Tareas

API REST con **Django** y **Django REST Framework** para administrar proyectos y sus tareas. Usa **PostgreSQL** y se levanta con **Docker Compose** en un solo comando.

## Funcionalidades

- CRUD de proyectos y tareas, con listados paginados.
- Tareas de un proyecto: `GET /api/projects/{id}/tasks/`.
- Filtros combinables de tareas por proyecto, estado y prioridad.
- Eliminación en cascada: al borrar un proyecto se borran sus tareas.
- Documentación con Swagger UI (OpenAPI 3).
- 13 pruebas automatizadas de las reglas de negocio principales.

## Tecnologías

Python 3.13 · Django 6.1 · Django REST Framework 3.18 · PostgreSQL 17 · psycopg 3.3 · django-filter 26.2 · drf-spectacular 0.30 · django-environ 0.14 · Docker Compose · Ruff 0.17

## Requisitos previos

- **Con Docker:** [Docker Desktop](https://www.docker.com/products/docker-desktop/).
- **Sin Docker:** Python 3.12 o superior, PostgreSQL 14 o superior y Git.

## Estructura del proyecto

```
projects-tasks-api/
├── config/            # settings.py (variables de entorno) y urls.py
├── projects/          # App de proyectos y tareas
│   ├── migrations/
│   ├── tests/         # Pruebas de modelos y de la API
│   ├── models.py
│   ├── serializers.py # Validaciones
│   ├── urls.py
│   └── views.py
├── .env.example
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

## Variables de entorno

Copia la plantilla: `copy .env.example .env` (Windows) o `cp .env.example .env` (Linux/macOS).

| Variable | Descripción | Por defecto |
|---|---|---|
| `DJANGO_SECRET_KEY` | Clave secreta de Django (**obligatoria**) | — |
| `DJANGO_DEBUG` | Modo de depuración | `False` |
| `POSTGRES_DB` | Nombre de la base de datos | `projects_db` |
| `POSTGRES_USER` | Usuario de PostgreSQL | `postgres` |
| `POSTGRES_PASSWORD` | Contraseña de PostgreSQL | (vacía) |
| `POSTGRES_HOST` | Host (en Docker se usa `db`) | `localhost` |
| `POSTGRES_PORT` | Puerto | `5432` |
| `POSTGRES_EXTERNAL_PORT` | Puerto del PostgreSQL de Docker en tu equipo | `5433` |

## Ejecución con Docker

```bash
git clone https://github.com/Natanael2005/projects-tasks-api.git
cd projects-tasks-api
docker compose up --build
```

Levanta PostgreSQL y la API, **aplica las migraciones** y deja la API en <http://localhost:8000>. El `.env` es opcional: sin él se usan valores por defecto.

```bash
docker compose exec web python manage.py test             # pruebas
docker compose exec web python manage.py createsuperuser  # usuario para /admin/
docker compose down                                       # detener (-v borra los datos)
```

## Ejecución local sin Docker

```bash
# 1. Entorno virtual y dependencias
python -m venv .venv
.venv\Scripts\activate              # Linux/macOS: source .venv/bin/activate
pip install -r requirements-dev.txt

# 2. Base de datos (después copia .env.example a .env y ajusta DJANGO_SECRET_KEY y tus credenciales)
psql -U postgres -c "CREATE DATABASE projects_db;"

# 3. Migraciones
python manage.py migrate

# 4. Servidor
python manage.py runserver
```

> Para las pruebas, el usuario de PostgreSQL necesita permiso `CREATEDB`: Django crea una base temporal `test_projects_db`.

## Pruebas

```bash
python manage.py test
ruff check .
```

Cubren el registro de proyectos y tareas, consultas, campos obligatorios, proyectos inexistentes, 404, borrado en cascada, filtros combinados y la validación de fechas (en la API y con una restricción `CHECK` en PostgreSQL).

## Documentación de la API

- Swagger UI: <http://localhost:8000/api/docs/> (también al abrir <http://localhost:8000>)
- Esquema OpenAPI: <http://localhost:8000/api/schema/>

## Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| `GET` · `POST` | `/api/projects/` | Listar / registrar proyectos |
| `GET` · `PUT` · `PATCH` · `DELETE` | `/api/projects/{id}/` | Consultar, actualizar o eliminar un proyecto (y sus tareas) |
| `GET` | `/api/projects/{id}/tasks/` | Tareas de un proyecto |
| `GET` · `POST` | `/api/tasks/` | Listar (con filtros) / registrar tareas |
| `GET` · `PUT` · `PATCH` · `DELETE` | `/api/tasks/{id}/` | Consultar, actualizar o eliminar una tarea |

- **Filtros:** `GET /api/tasks/?project=1&status=pending&priority=high` (se pueden usar por separado o combinados).
- **Valores permitidos:** estado `pending`, `in_progress`, `completed`; prioridad `low`, `medium`, `high`.

