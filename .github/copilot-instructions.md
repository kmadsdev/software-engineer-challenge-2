# Copilot instructions (swe-challenge)

## Project shape (big picture)
- Root folder is a Docker-first challenge workspace with multiple components:
  - `api/`: PHP 8.1+ Hyperf (Swoole) HTTP API (this is the only full backend app currently present).
  - `metric-generator/`: container image for generating metrics/load (see `metric-generator.sh`).
  - `TUI/`: Python terminal UI (`TUI/main.py`).
- The root `README.md` describes a Go microservices target architecture, but the implemented backend in this repo is the Hyperf app under `api/`.

## API (Hyperc/Swoole)
- Entrypoint: `api/bin/hyperf.php` (`composer start` runs `php ./bin/hyperf.php start`).
- Routing:
  - `api/config/routes.php` registers `/` via `App\Controller\IndexController@index`.
  - `api/routes.php` is currently empty (`Router::addServer('http', function () { ... })`).
  - When adding endpoints, follow Hyperf Router style (`use Hyperf\HttpServer\Router\Router;`) and place handlers under `api/app/**/Controller/`.
- Domain organization: feature folders under `api/app/` (e.g. `Alert/`, `Incident/`, `Metrics/`, `Health/`) with subfolders `Controller/`, `DTO/`, `Model/`, `Repository/`, `Service/`.

## Database + migrations
- DB config: `api/config/autoload/databases.php` (defaults: host `db`, database `hyperf`, user `root`).
- Migrations live in `api/migrations/` (e.g. alerts/incidents tables).
- Prefer using the existing Domain `Model/Repository/Service` layering when touching persistence.

## Local dev (preferred)
- Root compose is the main workspace orchestrator: `docker-compose.yml` (starts DB + supporting containers).
- Hyperf app also has its own compose: `api/docker-compose.yml` (exposes `9501:9501`).

## Testing, linting, formatting (API)
- Tests: run from `api/` via Composer
  - `composer test` (uses `co-phpunit` + `test/bootstrap.php`, config in `api/phpunit.xml.dist`).
- Static analysis: `composer analyse` (PHPStan; config `api/phpstan.neon.dist`, level 0).
- Formatting: `composer cs-fix` (php-cs-fixer).

## Conventions to mirror
- Strict types are used widely (`declare(strict_types=1);`). Keep it for new PHP files.
- Keep changes scoped to the implemented Hyperf app unless you also update docs to match.
- If you add new routes, update the most relevant routing file (`api/routes.php` for HTTP server routes, unless the project standardizes on `config/routes.php`).

## Quick commands (copy/paste)
```bash
# API (local)
cd api
composer install
composer start

# API tests
cd api
composer test

# API static analysis
cd api
composer analyse
```
