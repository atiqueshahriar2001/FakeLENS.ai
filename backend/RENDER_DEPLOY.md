# Deploy the backend to Render with Docker

Render builds the backend from `backend/Dockerfile`. The container runs Django
migrations at startup, then launches Gunicorn on Render's `$PORT`. Use a Render
PostgreSQL database; the Django settings accept Render's `DATABASE_URL`.

## 1. Create the Render PostgreSQL database

In the Render Dashboard, create a PostgreSQL database. Choose a region and keep
the database and web service in the same region. Copy the database's **Internal
Database URL**; use it only as the web service's `DATABASE_URL` environment
variable.

## 2. Create the backend web service

Create a new **Web Service** from the GitHub repository and configure:

- **Root Directory:** `backend`
- **Runtime:** Docker
- **Dockerfile Path:** `./Dockerfile`
- **Health Check Path:** `/api/health/`
- **Region:** the same region as the PostgreSQL database

Leave the Docker build and start commands at their defaults. Render builds this
Dockerfile and uses its `CMD` to run migrations and start Gunicorn.

## 3. Set Render environment variables

In the web service's Environment settings, add:

```text
DJANGO_DEBUG=False
DJANGO_SECRET_KEY=<generate-a-long-random-secret>
DATABASE_URL=<the-Postgres-Internal-Database-URL>
CORS_ALLOWED_ORIGINS=https://<your-vercel-domain>
FAKELENS_DEVICE=cpu
FAKELENS_PRELOAD_MODELS=False
FAKELENS_PRELOAD_GENERATION=False
```

Use the exact Vercel production origin, without a trailing slash. For example,
`https://fakelens.vercel.app`. `RENDER_EXTERNAL_HOSTNAME` is added to Django's
allowed hosts automatically. If you add a custom API domain, also add that host
to `DJANGO_ALLOWED_HOSTS` as a comma-separated list.

Render provides HTTPS at the service URL and forwards the original protocol to
Django. Do not put `localhost` or a frontend URL in `DATABASE_URL`.

## 4. Deploy and check the API

Deploy the service and open:

```text
https://<your-render-service>.onrender.com/api/health/
```

It should return `{"status":"ok","service":"FakeLENS.ai"}`. Check that the
trained checkpoints were included in the Docker image from the Render Shell:

```bash
python manage.py check_models
```

The repository's compact fine-tuned checkpoints total about 311 MB. The
pretrained Hugging Face base models download on first inference. To avoid
downloading them again after service replacement, attach a persistent disk if
your Render plan supports it and set `HF_HOME` to that disk's mount path.

## 5. Point Vercel at the API

In the Vercel project's Environment Variables, set:

```text
VITE_API_BASE_URL=https://<your-render-service>.onrender.com/api
VITE_USE_MOCK=false
```

Redeploy the frontend after changing build-time variables. Ensure the exact
Vercel production origin is listed in Render's `CORS_ALLOWED_ORIGINS`.
