# Copilot instructions (swe-observability-challenge)

## Big picture (source of truth)
- Source-of-truth priority: `code` → `docker-compose` → `config` → `documentation`.
- Treat root `README.md` as non-authoritative/outdated.
- Mental model: a single Hyperf (PHP + Swoole) API that ingests metrics, evaluates alerts, creates incidents, and exposes `/health` + `/metrics`, orchestrated by Docker Compose.

## Do not assume
- No Go microservices, no multiple backend services, no BFF, no React/web frontend.
- No Kubernetes/cloud deployment, no gRPC, no event streaming, no service mesh.

## Stack + runtime
- Language/runtime: PHP on Swoole.
- PHP version: >= 8.3.
- Database: MySQL.
- Orchestration: Docker Compose.

## Repository structure (what matters)
- `api/`: ONLY real backend application.
- `docker-compose.yml`: main local orchestrator.
- `api/docker-compose.yml`: API-specific compose for local runs.
- `metric-generator/`: metrics/load generator container.
- `TUI/`: Python terminal UI client.

## Backend (Hyperc/Hyperf)
- Location: `api/`
- Entrypoint: `api/bin/hyperf.php`
- Start: `cd api && composer start`
- HTTP port: `9501`

## Routing rules
- Primary routes file: `api/config/routes.php`
- Secondary routes file: `api/routes.php`
- Rule: all HTTP routes must use Hyperf Router and controller classes (no closures for real endpoints).

## Domain architecture (mandatory layering)
- Style: domain-driven, layered.
- Domains: `Alert`, `Incident`, `Metrics`, `Health` under `api/app/`.
- Mandatory layers per domain: `Controller/`, `Service/`, `Repository/`, `Model/`, `DTO/`.
- Responsibilities:
  - Controllers: HTTP only (no business logic).
  - Services: business rules + alert evaluation.
  - Repositories: all DB access.
  - Models: table representations.
  - DTOs: explicit request/response schemas.

## Observability logic (core scope)
- Alerts: CRUD + enable/disable; define threshold rules for metrics.
- Metrics ingestion:
  - Endpoint: `/metrics/ingest`
  - Payload: `{ "metricName": string, "appName": string, "value": number }`
  - Behavior: evaluate metrics against enabled alerts.
- Incidents:
  - Trigger: alert condition met.
  - Stored fields: `alert_id`, `timestamp`.

## Logging + public endpoints
- Request logging: JSON format on every relevant request.
- Health endpoint: `/health`
- Metrics endpoint: `/metrics`

## Database
- Container host: `db`
- Database: `hyperf`
- User: `root`
- Migrations: `api/migrations`
- Rules: no schema changes without migrations; persistence goes through repositories.

## Local developer workflow
- Preferred entrypoint: root `docker compose up -d` must bootstrap everything.
- API quality commands (run from `api/`):
  - Tests: `composer test` (co-phpunit)
  - Static analysis: `composer analyse` (PHPStan level 0)
  - Formatting: `composer cs-fix`

```bash
# Preferred (root)
docker compose up -d

# API (local)
cd api
composer install
composer start

# Quality
composer test
composer analyse
composer cs-fix
```
