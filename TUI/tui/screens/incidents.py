from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Container
from textual.screen import Screen
from textual.widgets import DataTable, Static

from tui.data import mock


class IncidentsScreen(Screen):
    def compose(self) -> ComposeResult:
        with Container():
            yield Static("Incidents", classes="-accent")
            yield Static(
                "Offline mock mode. Later: query /incidents and filters.",
                classes="-muted",
            )
            yield self._table()

    def _table(self) -> DataTable:
        table = DataTable(zebra_stripes=True)
        table.add_columns("ID", "Timestamp", "Alert", "App", "Metric", "Value")
        for inc in mock.list_incidents(limit=40):
            table.add_row(
                str(inc.id),
                inc.timestamp.strftime("%Y-%m-%d %H:%M:%SZ"),
                str(inc.alert_id),
                inc.app_name,
                inc.metric_name,
                f"{inc.value:.2f}",
            )
        table.cursor_type = "row"
        table.focus()
        return table
