"""
Alerts Screen - Full CRUD management for alert rules.
═══════════════════════════════════════════════════════════════════════════════
Features:
  - List all alerts with details
  - Create new alerts (n)
  - Toggle enable/disable (e)
  - Delete alerts (delete)
  - View details (enter)
"""
from __future__ import annotations

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, ScrollableContainer, Vertical
from textual.message import Message
from textual.screen import Screen
from textual.widgets import DataTable, Rule, Static

from tui.data import api, mock


def _get_alerts():
    """Fetch alerts from API or fallback to mock."""
    try:
        return api.list_alerts()
    except api.ApiError:
        return mock.list_alerts()


class AlertSelected(Message):
    """Message sent when an alert is selected."""

    def __init__(self, alert_id: int) -> None:
        super().__init__()
        self.alert_id = alert_id


class AlertsScreen(Screen):
    """Alerts management screen with full CRUD operations."""

    BINDINGS = [
        Binding("n", "create_alert", "New Alert", priority=True),
        Binding("e", "toggle_enabled", "Toggle On/Off", priority=True),
        Binding("x", "delete_alert", "Delete", priority=True),
        Binding("enter", "view_details", "Details", priority=True),
        Binding("up", "cursor_up", "Up", show=False),
        Binding("down", "cursor_down", "Down", show=False),
        Binding("escape", "go_back", "Back", show=False),
    ]

    def compose(self) -> ComposeResult:
        api_online = getattr(self.app, "api_online", False)

        with ScrollableContainer():
            # Header
            yield self._header(api_online)
            yield Rule()

            # Main layout
            with Horizontal(id="alerts-layout"):
                # Left: Alerts table
                with Vertical(id="alerts-table"):
                    yield Static("📋 All Alerts", classes="-accent")
                    yield Static(
                        "↑↓ Navigate │ Enter: Details │ n: New │ e: Toggle │ x: Delete",
                        classes="-muted",
                    )
                    yield self._table(api_online)

                # Right: Detail panel
                with Vertical(id="alerts-detail"):
                    yield self._detail()

    def _header(self, api_online: bool) -> Static:
        """Create screen header."""
        status = "🟢 Live" if api_online else "🔴 Mock"
        return Static(
            f"Alerts Management  │  {status}\n"
            "Configure threshold rules for metric monitoring",
            classes="screen-title",
        )

    def _table(self, api_online: bool) -> DataTable:
        """Create the alerts data table."""
        table = DataTable(zebra_stripes=True, id="alerts-datatable")
        table.add_columns("ID", "Name", "Metric", "Op", "Threshold", "Status")

        if api_online:
            for alert in _get_alerts():
                status = "✅ ON" if alert.enabled else "⭕ OFF"
                table.add_row(
                    str(alert.id),
                    alert.name[:25] if len(alert.name) > 25 else alert.name,
                    alert.metric[:20] if len(alert.metric) > 20 else alert.metric,
                    alert.operator,
                    f"{alert.threshold:.2f}",
                    status,
                    key=str(alert.id),
                )
        else:
            for alert in mock.list_alerts():
                status = "✅ ON" if alert.enabled else "⭕ OFF"
                table.add_row(
                    str(alert.id),
                    alert.app_name[:25],
                    alert.metric[:20],
                    alert.condition,
                    f"{alert.threshold:.2f}",
                    status,
                    key=str(alert.id),
                )

        table.cursor_type = "row"
        table.focus()
        return table

    def _detail(self) -> Static:
        """Create the detail panel placeholder."""
        return Static(
            "\n".join([
                "╔══════════════════════════════════╗",
                "║       📝 Alert Details           ║",
                "╚══════════════════════════════════╝",
                "",
                "Select an alert to view details.",
                "",
                "─── How Alerts Work ──────────────",
                "",
                "Alerts define conditions that",
                "trigger incidents when metrics",
                "exceed thresholds.",
                "",
                "Example:",
                "  cpu_usage > 80",
                "  memory_percent >= 90",
                "  response_time > 500",
                "",
                "─── Actions ──────────────────────",
                "",
                "  \\[n] Create new alert",
                "  \\[e] Enable/disable alert",
                "  \\[x] Remove alert",
                "  \\[Enter] View full details",
            ]),
            id="alerts-detail-text",
            classes="-muted",
        )

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        """Handle row selection in the table."""
        if event.data_table.id != "alerts-datatable":
            return

        row_key = event.row_key
        if row_key is None:
            return

        try:
            alert_id = int(str(row_key))
            self.post_message(AlertSelected(alert_id))
        except ValueError:
            pass

    def on_data_table_row_highlighted(self, event: DataTable.RowHighlighted) -> None:
        """Update detail panel when row is highlighted (arrow keys)."""
        if event.data_table.id != "alerts-datatable":
            return

        row_key = event.row_key
        if row_key is None:
            return

        try:
            alert_id = int(str(row_key))
            self._update_detail(alert_id)
        except ValueError:
            pass

    def _update_detail(self, alert_id: int) -> None:
        """Update the detail panel with alert info."""
        api_online = getattr(self.app, "api_online", False)
        detail = self.query_one("#alerts-detail-text", Static)

        if api_online:
            alert = api.get_alert(alert_id)
            if alert is None:
                detail.update("❌ Alert not found")
                return

            status_icon = "✅" if alert.enabled else "⭕"
            status_text = "ENABLED" if alert.enabled else "DISABLED"

            detail.update(
                "\n".join([
                    "╔══════════════════════════════════╗",
                    "║       📝 Alert Details           ║",
                    "╚══════════════════════════════════╝",
                    "",
                    f"ID:        {alert.id}",
                    f"Name:      {alert.name}",
                    f"Status:    {status_icon} {status_text}",
                    "",
                    "─── Condition ────────────────────",
                    "",
                    f"  Metric:    {alert.metric}",
                    f"  Operator:  {alert.operator}",
                    f"  Threshold: {alert.threshold:.2f}",
                    "",
                    f"  Rule: {alert.metric} {alert.operator} {alert.threshold}",
                    "",
                    "─── Timestamps ───────────────────",
                    "",
                    f"  Created: {alert.created_at or '-'}",
                    f"  Updated: {alert.updated_at or '-'}",
                    "",
                    "─── Actions ──────────────────────",
                    "",
                    f"  \\[e] {'Disable' if alert.enabled else 'Enable'} this alert",
                    "  \\[x] Remove this alert",
                ])
            )
        else:
            # Mock mode
            alert = next((a for a in mock.list_alerts() if a.id == alert_id), None)
            if alert is None:
                detail.update("❌ Alert not found")
                return

            status_icon = "✅" if alert.enabled else "⭕"

            detail.update(
                "\n".join([
                    "╔══════════════════════════════════╗",
                    "║   📝 Alert Details (Mock)        ║",
                    "╚══════════════════════════════════╝",
                    "",
                    f"ID:      {alert.id}",
                    f"App:     {alert.app_name}",
                    f"Title:   {alert.title}",
                    f"Status:  {status_icon}",
                    "",
                    "─── Condition ────────────────────",
                    "",
                    f"  Metric:    {alert.metric}",
                    f"  Condition: {alert.condition}",
                    f"  Threshold: {alert.threshold:.2f}",
                ])
            )

    def on_alert_selected(self, message: AlertSelected) -> None:
        """Handle alert selection (Enter key)."""
        self._update_detail(message.alert_id)

    def action_view_details(self) -> None:
        """View details of selected alert."""
        table = self.query_one("#alerts-datatable", DataTable)
        row_key = table.cursor_row
        if row_key is None:
            return

        try:
            row_data = table.get_row_at(row_key)
            alert_id = int(row_data[0])
            self._update_detail(alert_id)
        except (IndexError, ValueError):
            pass

    def action_toggle_enabled(self) -> None:
        """Toggle the enabled status of the selected alert."""
        api_online = getattr(self.app, "api_online", False)
        if not api_online:
            self.notify("⚠️ Cannot modify alerts in offline mode", severity="warning")
            return

        table = self.query_one("#alerts-datatable", DataTable)
        row_key = table.cursor_row
        if row_key is None:
            self.notify("Select an alert first", severity="warning")
            return

        try:
            row_data = table.get_row_at(row_key)
            alert_id = int(row_data[0])
            current_enabled = "ON" in row_data[5]

            if current_enabled:
                result = api.disable_alert(alert_id)
                action = "disabled"
            else:
                result = api.enable_alert(alert_id)
                action = "enabled"

            if result:
                self.notify(f"✅ Alert {alert_id} {action}")
                self.app.action_refresh()
            else:
                self.notify(f"❌ Failed to toggle alert", severity="error")

        except (IndexError, ValueError) as e:
            self.notify(f"❌ Error: {e}", severity="error")

    def action_delete_alert(self) -> None:
        """Delete the selected alert."""
        api_online = getattr(self.app, "api_online", False)
        if not api_online:
            self.notify("⚠️ Cannot delete alerts in offline mode", severity="warning")
            return

        table = self.query_one("#alerts-datatable", DataTable)
        row_key = table.cursor_row
        if row_key is None:
            self.notify("Select an alert first", severity="warning")
            return

        try:
            row_data = table.get_row_at(row_key)
            alert_id = int(row_data[0])

            if api.delete_alert(alert_id):
                self.notify(f"🗑️ Alert {alert_id} deleted")
                self.app.action_refresh()
            else:
                self.notify("❌ Failed to delete alert", severity="error")

        except (IndexError, ValueError) as e:
            self.notify(f"❌ Error: {e}", severity="error")

    def action_create_alert(self) -> None:
        """Open the create alert form."""
        from tui.screens.create_alert import CreateAlertScreen

        self.app._swap_screen(CreateAlertScreen(), "create_alert")

    def action_cursor_up(self) -> None:
        """Move cursor up."""
        try:
            table = self.query_one("#alerts-datatable", DataTable)
            table.action_cursor_up()
        except Exception:
            pass

    def action_cursor_down(self) -> None:
        """Move cursor down."""
        try:
            table = self.query_one("#alerts-datatable", DataTable)
            table.action_cursor_down()
        except Exception:
            pass

    def action_go_back(self) -> None:
        """Go back to dashboard."""
        self.app.action_go_dashboard()
