# product_service

API REST de productos desarrollada con Django REST Framework y desplegable con Docker Compose. La aplicación se ejecuta con Gunicorn sin privilegios de root; PostgreSQL 15 funciona como servicio separado, con almacenamiento persistente y sin publicar su puerto al host.

## Arquitectura

```text
Cliente / Postman
       | HTTP :8000 (publicado como 8000-8001 para permitir escala local)
       v
+--------------------------------------+
| web: Django + DRF + Gunicorn         |
| usuario no privilegiado: appuser     |
+------------------+-------------------+
                   | backend_net / :5432
                   v
+--------------------------------------+
| db: PostgreSQL 15-alpine             |
| puerto accesible solo en la red Docker|
+------------------+-------------------+
                   v
             postgres_data
```

## Requisitos

- Git
- Docker Desktop con Docker Compose v2 en ejecución
- Para desarrollo local fuera de Docker: Python 3.11 y `pip`

## Obtener el proyecto desde GitHub

Reemplaza `<usuario>` y `<repositorio>` por los datos del repositorio público:

```powershell
git clone https://github.com/<usuario>/<repositorio>.git
cd <repositorio>
```

## Configuración y despliegue con Docker

Desde la carpeta que contiene `Dockerfile` y `docker-compose.yml`:

```powershell
Copy-Item .env.example .env
```

Edita `.env` y asigna una clave Django y contraseña PostgreSQL fuertes y únicas. No publiques ni compartas ese archivo. Luego construye e inicia los servicios:

```powershell
docker compose up --build -d
docker compose ps
```

Compose ejecuta las migraciones al iniciar `web` y espera a que PostgreSQL esté saludable. La aplicación queda disponible en `http://localhost:8000`; las dos réplicas locales pueden ocupar los puertos 8000 y 8001.

Para observar actividad y consumo:

```powershell
docker compose logs --tail=40 web
docker stats --no-stream
```

Para detener los contenedores y conservar los datos:

```powershell
docker compose down
```

Para borrar también los datos persistidos de PostgreSQL, solo cuando sea intencional:

```powershell
docker compose down -v
```

### Escalado local

El mapeo de puertos usa el rango 8000-8001 para evitar colisiones entre réplicas:

```powershell
docker compose up -d --scale web=2
docker compose ps
```

## Desarrollo local sin Docker

Se requiere Python 3.11. Desde esta carpeta, en PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

Sin variables `POSTGRES_*`, Django utiliza SQLite solamente para esta validación local. En Docker, las variables de `.env` configuran PostgreSQL.

## API

| Método | Ruta | Descripción |
| --- | --- | --- |
| `GET` | `/health/` | Verifica que la base de datos responda a `SELECT 1`; retorna 200 o 503. |
| `GET` | `/api/products/` | Lista productos. |
| `POST` | `/api/products/` | Crea un producto. |
| `GET` | `/api/products/{id}/` | Consulta un producto. |
| `PUT`, `PATCH` | `/api/products/{id}/` | Actualiza un producto. |
| `DELETE` | `/api/products/{id}/` | Elimina un producto. |

Ejemplo de creación:

```json
{
  "nombre": "Laptop Lenovo ThinkPad",
  "precio": "3500.00",
  "stock": 12,
  "categoria": "Computo"
}
```

## Decisiones técnicas

- Build Docker multi-stage basado en `python:3.11-slim`; las herramientas de compilación quedan fuera de la imagen de ejecución.
- Usuario `appuser` sin privilegios y Gunicorn como servidor WSGI.
- `.dockerignore` y `.gitignore` excluyen entornos virtuales, SQLite y secretos.
- PostgreSQL 15 usa el volumen `postgres_data` y no publica el puerto 5432 al host.
- Las credenciales y configuración se suministran por `.env`; `.env.example` contiene solo valores de muestra.
- El health check consulta realmente PostgreSQL y el estado de salud del contenedor comprueba `/health/`.

## Publicar una copia propia en GitHub

Después de crear un repositorio vacío en tu cuenta, desde esta carpeta:

```powershell
git init
git add .
git status
git commit -m "feat: implementar API Django con Docker y PostgreSQL"
git branch -M main
git remote add origin https://github.com/<usuario>/<repositorio>.git
git push -u origin main
```

Confirma que `.env`, `db.sqlite3`, `.venv/` y `venv/` no aparezcan entre los archivos preparados para Git.
