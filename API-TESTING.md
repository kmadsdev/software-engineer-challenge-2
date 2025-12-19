# API Testing Guide
This document describes how to run, inspect, and test the **SWE Observability API** locally using Docker. It also provides example requests and expected responses for all public endpoints.


## Prerequisites
- Docker >= 24 & Docker Compose v2
- `curl` & `jq` (optional, but recommended for formatting JSON)


## Project Lifecycle
### Build & Start the Stack
```bash
docker compose up -d --build
```

<br>

### Inspect API Logs
```bash
docker logs sweo-api --tail 25
```

<br>

### Restart the API Container
```bash
docker restart sweo-api
```



<br><br>
<hr>
<br><br>



## Endpoints
### Health Check
Checks application and database health.
```bash
curl -s http://localhost:9501/health | jq .
```
Expected response:
```json
{
  "status": "ok",
  "database": true,
  "timestamp": "2025-12-19T12:41:15+00:00"
}
```
Notes:
- `database: true` confirms MySQL connectivity
- Used by orchestrators and uptime checks


<br><br>


### Metrics Endpoint
Exposes metrics for prometheus
```bash
curl -s http://localhost:9501/metrics
```

Example output:
```text
# HELP app_requests_total Total HTTP requests processed
# TYPE app_requests_total counter
app_requests_total 1

# HELP app_health Application health status (1 = healthy)
# TYPE app_health gauge
app_health 1
```

Notes:
- Endpoint is scrape-ready for Prometheus
- No authentication by design (internal usage)


<br><br>


### List Alerts
Returns all configured alerts.
```bash
curl -s http://localhost:9501/alerts | jq .
```

Example response:
```json
[
  {
    "id": 2,
    "name": "High CPU",
    "metric": "cpu_usage",
    "operator": ">",
    "threshold": 80,
    "enabled": 1,
    "created_at": "2025-12-19 12:37:34",
    "updated_at": "2025-12-19 12:37:34"
  },
  {
    "id": 1,
    "name": "High CPU",
    "metric": "cpu_usage",
    "operator": ">",
    "threshold": 80,
    "enabled": 0,
    "created_at": "2025-12-19 12:07:37",
    "updated_at": "2025-12-19 12:08:42"
  }
]
```

Notes:
- `enabled = 1` → active alert
- `enabled = 0` → ignored


<br><br>


### Create Alert
Creates a new alert rule.
```bash
curl -s -X POST http://localhost:9501/alerts \
  -H "Content-Type: application/json" \
  -d '{"name":"High CPU","metric":"cpu_usage","operator":">","threshold":80}' | jq .
```

Response:
```json
{
  "id": 2,
  "name": "High CPU",
  "metric": "cpu_usage",
  "operator": ">",
  "threshold": 80,
  "created_at": "2025-12-19 12:37:34",
  "updated_at": "2025-12-19 12:37:34"
}
```

Validation rules:
- `operator` ∈ `>`, `<`, `>=`, `<=`, `==`
- `threshold` must be numeric


<br><br>


### Ingest Metrics
Pushes metric data into the system and evaluates alert rules.
```bash
curl -s -X POST http://localhost:9501/metrics/ingest \
  -H "Content-Type: application/json" \
  -d '{"metricName":"cpu_usage","appName":"web-server-01","value":95}' | jq .
```

Second example (triggering alert):
```bash
curl -s -X POST http://localhost:9501/metrics/ingest \
  -H "Content-Type: application/json" \
  -d '{"metricName":"cpu_usage","appName":"web-server-01","value":99}' | jq .
```

Behavior:
- Matches enabled alerts by `metricName`
- Evaluates operator + threshold
- Creates an incident when condition is met



<br><br>
<hr>
<br><br>



## Final Validation
Run static analysis:
```bash
docker exec sweo-api composer analyse 2>&1
```

Run test suite:
```bash
docker exec sweo-api composer test 2>&1
```

Both commands must exit with code `0` before considering the system stable.



<br><br>
<hr>
<br><br>



## Notes
- All endpoints emit structured JSON logs
- System auto-configures on `docker compose up`
- Designed for local-first and Kubernetes-ready deployment
