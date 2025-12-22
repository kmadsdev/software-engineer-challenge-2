# HELPME — running containers & testing the API

This repo is Docker-first. The authoritative backend is the Hyperf API in `api/` (PHP + Swoole) and it is expected to run via Docker Compose.

## Prerequisites
- Docker Desktop (or Docker Engine) + Docker Compose v2 (`docker compose version`).
- Ports available on your machine:
	- `9501` (API)
	- `3306` (MySQL)

## Quick start (recommended)
From the repo root `swe-challenge/`:

### Start backend
```bash
docker compose up -d
```
```bash
docker exec sweo-api php bin/hyperf.php migrate
```
Confirm everything is up:
```bash
docker compose ps
```
### Run TUI
```bash
cd TUI
```
```bash
source .venv/bin/activate
```
```bash
python -m tui
```


Expected services/containers:
- `api` → container `sweo-api` (Hyperc/Hyperf HTTP server)
- `db` → container `sweo-db` (MySQL)
- `metric-generator` → container `sweo-metric-generator` (sends metrics periodically)



## API endpoints (smoke checks)
The API is exposed on [http://localhost:9501](http://localhost:9501)

### Root endpoint
```bash
curl -i http://localhost:9501/
```

### Health & metrics
Project scope requires these endpoints:
- `GET /health`
- `GET /metrics`

Try:
```bash
curl -i http://localhost:9501/health
curl -i http://localhost:9501/metrics
```

### Metrics ingestion
Project scope requires:
- `POST /metrics/ingest`
- Payload:
	`{ "metricName": string, "appName": string, "value": number }`

Example request:
```bash
curl -i -X POST http://localhost:9501/metrics/ingest \
	-H 'Content-Type: application/json' \
	-d '{"metricName":"throughput","appName":"ms-system-01","value":1234}'
```

## Viewing logs
From repo root:
```bash
docker compose logs -f api
docker compose logs -f db
docker compose logs -f metric-generator
```

Or directly:
```bash
docker logs -f sweo-api
```

## Running tests (two options)
### Option A: Run tests inside the API container (recommended)
This avoids local PHP/Swoole installation issues.
```bash
docker exec -i sweo-api sh -lc 'cd /opt/www && composer test'
```

### Option B: Run tests on the host (API folder)
If you already have PHP >= 8.3 with Swoole installed locally:
```bash
cd api
composer install
composer test
```

## Common issues & fixes
### "docker compose" fails to parse YAML
Validate the compose file:
```bash
docker compose config
```

### API container is restarting / crashing
Check logs:
```bash
docker logs --tail=200 sweo-api
```

### Container name conflict ("/sweo-api is already in use")
Remove the old container and bring the stack up again:
```bash
docker rm -f sweo-api || true
docker compose up -d
```

### Clean reset (nukes DB data)
```bash
docker compose down -v
docker compose up -d --build
```

## Notes
- The API listens on `0.0.0.0:9501` inside the container and is published to `localhost:9501`.
- The API container bind-mounts `./api` to `/opt/www` for fast iteration.
- MySQL defaults (from compose): database `hyperf`, user `root`, empty password.
