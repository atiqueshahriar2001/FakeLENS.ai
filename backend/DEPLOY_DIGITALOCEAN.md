# Deploy the backend on a DigitalOcean Droplet

This Compose stack runs Django, PostgreSQL, and Caddy. PostgreSQL and the
Hugging Face cache use named volumes; Caddy obtains and renews HTTPS
certificates for `API_DOMAIN`.

## 1. Create and prepare the Droplet

- Create an Ubuntu Droplet with a public IPv4 address and enough disk for the
  Python/PyTorch image and model cache. The compact trained checkpoints in this
  repository are about 311 MB; Hugging Face base-model downloads need additional
  disk space and memory.
- Point a DNS name (for example, `api.example.com`) to the Droplet's IPv4 address.
- Install Docker Engine with the Compose plugin, then allow inbound SSH (22),
  HTTP (80), and HTTPS (443) in the DigitalOcean Cloud Firewall. PostgreSQL
  (5432) and Django (8000) are not exposed publicly by this Compose file.

## 2. Configure and start

From the repository root on the Droplet:

```bash
cd backend
cp .env.example .env
```

Edit `backend/.env` and set at least:

```dotenv
DJANGO_DEBUG=False
DJANGO_SECRET_KEY=<a-long-random-secret>
DJANGO_ALLOWED_HOSTS=api.example.com
CORS_ALLOWED_ORIGINS=https://your-frontend.ondigitalocean.app
DB_NAME=fakelens
DB_USER=fakelens
DB_PASSWORD=<a-strong-database-password>
API_DOMAIN=api.example.com
```

Keep `.env` private. Set `CORS_ALLOWED_ORIGINS` to the exact deployed frontend
origin (no trailing slash). If you attach a custom frontend domain, use that
origin instead.

Then build and start the services:

```bash
docker compose -f docker-compose.yml up -d --build
docker compose -f docker-compose.yml ps
docker compose -f docker-compose.yml logs -f api caddy
```

The API health endpoint is `https://api.example.com/api/health/`. Django runs
migrations when the API container starts. The trained checkpoint files are
included in the image; pretrained Hugging Face model files are downloaded on
first use and retained in the `hf_cache` volume.

For later releases, pull the latest Git commit and run
`docker compose -f docker-compose.yml up -d --build` again. Back up the
`postgres_data` volume before maintenance that could remove Docker volumes.
