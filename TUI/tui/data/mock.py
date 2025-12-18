from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from random import Random


@dataclass(frozen=True)
class Alert:
    id: int
    app_name: str
    title: str
    metric: str
    condition: str
    threshold: float
    enabled: bool


@dataclass(frozen=True)
class Incident:
    id: int
    alert_id: int
    app_name: str
    metric_name: str
    value: float
    timestamp: datetime


_rng = Random(7)


def list_alerts() -> list[Alert]:
    return [
        Alert(
            id=1,
            app_name="ms-system-01",
            title="Tempo de Resposta",
            metric="response_time",
            condition=">=",
            threshold=2,
            enabled=True,
        ),
        Alert(
            id=2,
            app_name="ms-system-01",
            title="Porcentagem de Erros",
            metric="error_rate_percentile",
            condition=">",
            threshold=1,
            enabled=True,
        ),
        Alert(
            id=3,
            app_name="ms-system-01",
            title="Quantidade de Requisições",
            metric="throughput",
            condition="<=",
            threshold=1,
            enabled=False,
        ),
        Alert(
            id=4,
            app_name="ms-system-02",
            title="Tempo de Resposta",
            metric="response_time",
            condition="=",
            threshold=3,
            enabled=True,
        ),
        Alert(
            id=5,
            app_name="ms-system-02",
            title="Porcentagem de Erros",
            metric="error_rate_percentile",
            condition=">",
            threshold=0,
            enabled=True,
        ),
        Alert(
            id=6,
            app_name="ms-system-02",
            title="Quantidade de Requisições",
            metric="throughput",
            condition=">",
            threshold=4,
            enabled=True,
        ),
    ]


def list_incidents(limit: int = 25) -> list[Incident]:
    now = datetime.now(tz=UTC)
    alerts = list_alerts()
    incidents: list[Incident] = []
    for idx in range(limit):
        alert = alerts[idx % len(alerts)]
        base = alert.threshold
        # Create values which often "violate" the threshold for a nicer demo.
        if alert.condition in (">", ">="):
            value = _rng.uniform(base * 0.6, base * 2.5 + 1)
        elif alert.condition in ("<", "<="):
            value = _rng.uniform(0, base * 1.6 + 1)
        else:
            value = _rng.uniform(max(0, base - 2), base + 2)

        incidents.append(
            Incident(
                id=1000 + idx,
                alert_id=alert.id,
                app_name=alert.app_name,
                metric_name=alert.metric,
                value=float(value),
                timestamp=now - timedelta(minutes=idx * 7),
            )
        )
    return incidents
