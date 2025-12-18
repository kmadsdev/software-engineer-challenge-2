from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Container, Horizontal
from textual.message import Message
from textual.screen import Screen
from textual.widgets import DataTable, Static

from tui.data import mock


class AlertSelected(Message):
    def __init__(self, alert_id: int) -> None:
        super().__init__()
        self.alert_id = alert_id


class AlertsScreen(Screen):
    def compose(self) -> ComposeResult:
        with Container():
            yield Static("Alerts", classes="-accent")
            yield Static(
                "Offline mock mode. Later: query /alerts, enable/disable, edit thresholds.",
                classes="-muted",
            )
            with Horizontal(id="alerts-layout"):
                yield Container(self._table(), id="alerts-table")
                yield Container(self._detail(), id="alerts-detail")

    def _table(self) -> DataTable:
        table = DataTable(zebra_stripes=True, id="alerts-datatable")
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
                key=str(alert.id),
            )
        table.cursor_type = "row"
        table.focus()
        return table

    def _detail(self) -> Static:
        return Static(
            "Select an alert to view details.",
            id="alerts-detail-text",
            classes="-muted",
        )

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        if event.data_table.id != "alerts-datatable":
            return

        row_key = event.row_key
        if row_key is None:
            return

        try:
            alert_id = int(str(row_key))
        except ValueError:
            return

        self.post_message(AlertSelected(alert_id))

    def on_alert_selected(self, message: AlertSelected) -> None:
        alert = next((a for a in mock.list_alerts() if a.id == message.alert_id), None)
        detail = self.query_one("#alerts-detail-text", Static)
        if alert is None:
            detail.update("(Alert not found)")
            return

        detail.update(
            "\n".join(
                [
                    "Details",
                    "",
                    f"ID: {alert.id}",
                    f"App: {alert.app_name}",
                    f"Title: {alert.title}",
                    f"Metric: {alert.metric}",
                    f"Condition: {alert.condition}",
                    f"Threshold: {alert.threshold:.2f}",
                    f"Enabled: {'yes' if alert.enabled else 'no'}",
                ]
            )
        )
