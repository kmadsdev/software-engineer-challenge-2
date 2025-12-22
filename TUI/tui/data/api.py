"""
API client module – connects the TUI to the Hyperf backend.

Base URL defaults to http://localhost:9501 (Docker default).
Override with the SWEO_API_URL environment variable.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

import requests

API_BASE_URL = os.environ.get("SWEO_API_URL", "http://localhost:9501")
TIMEOUT = 5  # seconds


# ---------------------------------------------------------------------------
# Data classes (mirror backend schema)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Alert:
    id: int
    name: str
    metric: str
    operator: str
    threshold: float
    enabled: bool
    created_at: str | None = None
    updated_at: str | None = None


@dataclass(frozen=True)
class Incident:
    id: int
    alert_id: int | None
    app_name: str
    metric_name: str
    value: float
    created_at: str | None = None


@dataclass(frozen=True)
class HealthStatus:
    status: str
    database: bool
    timestamp: str


# ---------------------------------------------------------------------------
# HTTP helpers
# ---------------------------------------------------------------------------
class ApiError(Exception):
    """Raised when the API returns an error or is unreachable."""

    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.status_code = status_code


def _url(path: str) -> str:
    return f"{API_BASE_URL.rstrip('/')}/{path.lstrip('/')}"


def _get(path: str) -> Any:
    try:
        resp = requests.get(_url(path), timeout=TIMEOUT)
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException as exc:
        raise ApiError(str(exc)) from exc


def _post(path: str, json: dict[str, Any] | None = None) -> Any:
    try:
        resp = requests.post(_url(path), json=json, timeout=TIMEOUT)
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException as exc:
        raise ApiError(str(exc)) from exc


def _patch(path: str, json: dict[str, Any] | None = None) -> Any:
    try:
        resp = requests.patch(_url(path), json=json, timeout=TIMEOUT)
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException as exc:
        raise ApiError(str(exc)) from exc


def _put(path: str, json: dict[str, Any] | None = None) -> Any:
    try:
        resp = requests.put(_url(path), json=json, timeout=TIMEOUT)
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException as exc:
        raise ApiError(str(exc)) from exc


def _delete(path: str) -> Any:
    try:
        resp = requests.delete(_url(path), timeout=TIMEOUT)
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException as exc:
        raise ApiError(str(exc)) from exc


# ---------------------------------------------------------------------------
# Public API functions
# ---------------------------------------------------------------------------
def health() -> HealthStatus:
    """GET /health – check API and database status."""
    data = _get("/health")
    return HealthStatus(
        status=data.get("status", "unknown"),
        database=bool(data.get("database")),
        timestamp=data.get("timestamp", ""),
    )


def is_api_available() -> bool:
    """Return True if API responds to /health."""
    try:
        health()
        return True
    except ApiError:
        return False


# ---------------------------------------------------------------------------
# Alerts
# ---------------------------------------------------------------------------
def list_alerts() -> list[Alert]:
    """GET /alerts – list all alerts."""
    data = _get("/alerts")
    return [
        Alert(
            id=int(a["id"]),
            name=a.get("name", ""),
            metric=a.get("metric", ""),
            operator=a.get("operator", ""),
            threshold=float(a.get("threshold", 0)),
            enabled=bool(a.get("enabled")),
            created_at=a.get("created_at"),
            updated_at=a.get("updated_at"),
        )
        for a in data
    ]


def get_alert(alert_id: int) -> Alert | None:
    """GET /alerts/{id} – get single alert."""
    try:
        a = _get(f"/alerts/{alert_id}")
        return Alert(
            id=int(a["id"]),
            name=a.get("name", ""),
            metric=a.get("metric", ""),
            operator=a.get("operator", ""),
            threshold=float(a.get("threshold", 0)),
            enabled=bool(a.get("enabled")),
            created_at=a.get("created_at"),
            updated_at=a.get("updated_at"),
        )
    except ApiError:
        return None


def create_alert(name: str, metric: str, operator: str, threshold: float) -> Alert:
    """POST /alerts – create a new alert."""
    a = _post("/alerts", {"name": name, "metric": metric, "operator": operator, "threshold": threshold})
    return Alert(
        id=int(a["id"]),
        name=a.get("name", ""),
        metric=a.get("metric", ""),
        operator=a.get("operator", ""),
        threshold=float(a.get("threshold", 0)),
        enabled=bool(a.get("enabled", True)),
        created_at=a.get("created_at"),
        updated_at=a.get("updated_at"),
    )


def update_alert(alert_id: int, **fields: Any) -> Alert | None:
    """PUT /alerts/{id} – update an alert."""
    try:
        a = _put(f"/alerts/{alert_id}", fields)
        return Alert(
            id=int(a["id"]),
            name=a.get("name", ""),
            metric=a.get("metric", ""),
            operator=a.get("operator", ""),
            threshold=float(a.get("threshold", 0)),
            enabled=bool(a.get("enabled")),
            created_at=a.get("created_at"),
            updated_at=a.get("updated_at"),
        )
    except ApiError:
        return None


def enable_alert(alert_id: int) -> Alert | None:
    """PATCH /alerts/{id}/enable."""
    try:
        a = _patch(f"/alerts/{alert_id}/enable")
        return Alert(
            id=int(a["id"]),
            name=a.get("name", ""),
            metric=a.get("metric", ""),
            operator=a.get("operator", ""),
            threshold=float(a.get("threshold", 0)),
            enabled=bool(a.get("enabled")),
            created_at=a.get("created_at"),
            updated_at=a.get("updated_at"),
        )
    except ApiError:
        return None


def disable_alert(alert_id: int) -> Alert | None:
    """PATCH /alerts/{id}/disable."""
    try:
        a = _patch(f"/alerts/{alert_id}/disable")
        return Alert(
            id=int(a["id"]),
            name=a.get("name", ""),
            metric=a.get("metric", ""),
            operator=a.get("operator", ""),
            threshold=float(a.get("threshold", 0)),
            enabled=bool(a.get("enabled")),
            created_at=a.get("created_at"),
            updated_at=a.get("updated_at"),
        )
    except ApiError:
        return None


def delete_alert(alert_id: int) -> bool:
    """DELETE /alerts/{id}."""
    try:
        _delete(f"/alerts/{alert_id}")
        return True
    except ApiError:
        return False


# ---------------------------------------------------------------------------
# Incidents
# ---------------------------------------------------------------------------
def list_incidents() -> list[Incident]:
    """GET /incidents – list all incidents."""
    data = _get("/incidents")
    return [
        Incident(
            id=int(i["id"]),
            alert_id=int(i["alert_id"]) if i.get("alert_id") else None,
            app_name=i.get("app_name", ""),
            metric_name=i.get("metric_name", ""),
            value=float(i.get("value", 0)),
            created_at=i.get("created_at"),
        )
        for i in data
    ]


def get_incident(incident_id: int) -> Incident | None:
    """GET /incidents/{id}."""
    try:
        i = _get(f"/incidents/{incident_id}")
        return Incident(
            id=int(i["id"]),
            alert_id=int(i["alert_id"]) if i.get("alert_id") else None,
            app_name=i.get("app_name", ""),
            metric_name=i.get("metric_name", ""),
            value=float(i.get("value", 0)),
            created_at=i.get("created_at"),
        )
    except ApiError:
        return None


def delete_incident(incident_id: int) -> bool:
    """DELETE /incidents/{id}."""
    try:
        _delete(f"/incidents/{incident_id}")
        return True
    except ApiError:
        return False


# ---------------------------------------------------------------------------
# Metrics ingestion
# ---------------------------------------------------------------------------
def ingest_metric(metric_name: str, app_name: str, value: float) -> dict[str, Any]:
    """POST /metrics/ingest – send a metric value to trigger alert evaluation."""
    return _post("/metrics/ingest", {"metricName": metric_name, "appName": app_name, "value": value})
