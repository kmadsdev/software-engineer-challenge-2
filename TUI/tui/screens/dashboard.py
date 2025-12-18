from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Container, Horizontal
from textual.screen import Screen
from textual.widgets import DataTable, Static

from tui.data import mock


class DashboardScreen(Screen):
    def compose(self) -> ComposeResult:
        with Container():
            yield Static("Dashboard", classes="-accent")
            yield Static(
                "Offline mock mode. Later: connect to API endpoints.",
                classes="-muted",
            )
            with Horizontal():
                yield Container(self._alerts_table(), id="dash-alerts")
                yield Container(self._summary(), id="dash-summary")

    def _alerts_table(self) -> DataTable:
        table = DataTable(zebra_stripes=True)
        table.add_columns("ID", "App", "Title", "Metric", "Cond", "Threshold", "Enabled")
        for alert in mock.list_alerts():
            table.add_row(
                str(alert.id),
                alert.app_name,
                alert.title,
                alert.metric,
                alert.condition,
                f"{alert.threshold:.2f}",
                "yes" if alert.enabled else "no",
            )
        table.cursor_type = "row"
        table.focus()
        return table

    def _summary(self) -> Static:
        alerts = mock.list_alerts()
        enabled = sum(1 for a in alerts if a.enabled)
        disabled = len(alerts) - enabled
        incidents = mock.list_incidents(limit=25)

        by_app: dict[str, int] = {}
        for inc in incidents:
            by_app[inc.app_name] = by_app.get(inc.app_name, 0) + 1

        top_apps = sorted(by_app.items(), key=lambda kv: kv[1], reverse=True)[:4]
        top_lines = "\n".join([f"- {app}: {count}" for app, count in top_apps]) or "- (none)"

        return Static(
            "\n".join(
                [
                    "Summary",
                    "",
                    f"Alerts: {len(alerts)}",
                    f"Enabled: {enabled}",
                    f"Disabled: {disabled}",
                    "",
                    "Top apps (incidents):",
                    top_lines,
                ]
            ),
            classes="-muted",
        )
