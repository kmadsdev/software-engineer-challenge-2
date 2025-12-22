"""
Incidents Screen - View and manage triggered incidents.
═══════════════════════════════════════════════════════════════════════════════
Features:
  - List all incidents with timestamps
  - View incident details with alert info
  - Delete incidents
"""
from __future__ import annotations

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, ScrollableContainer, Vertical
from textual.message import Message
from textual.screen import Screen
from textual.widgets import DataTable, Rule, Static

from tui.data import api, mock


def _get_incidents():
    """Fetch incidents from API or fallback to mock."""
    try:
        return api.list_incidents()
    except api.ApiError:
        return mock.list_incidents()


class IncidentSelected(Message):
    """Message sent when an incident is selected."""

    def __init__(self, incident_id: int) -> None:
        super().__init__()
        self.incident_id = incident_id


class IncidentsScreen(Screen):
    """Incidents management screen."""

    BINDINGS = [
        Binding("enter", "view_details", "Details", priority=True),
        Binding("x", "delete_incident", "Delete", priority=True),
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
            with Horizontal(id="incidents-layout"):
                # Left: Incidents table
                with Vertical(id="incidents-table"):
                    yield Static("🚨 All Incidents", classes="-accent")
                    yield Static(
                        "↑↓ Navigate │ Enter: Details │ x: Delete │ \\[r] Refresh",
                        classes="-muted",
                    )
                    yield self._table(api_online)

                # Right: Detail panel
                with Vertical(id="incidents-detail"):
                    yield self._detail()

    def _header(self, api_online: bool) -> Static:
        """Create screen header."""
        status = "🟢 Live" if api_online else "🔴 Mock"
        return Static(
            f"Incidents Log  │  {status}\n"
            "Triggered alerts and their details",
            classes="screen-title",
        )

    def _table(self, api_online: bool) -> DataTable:
        """Create the incidents data table."""
        table = DataTable(zebra_stripes=True, id="incidents-datatable")
        table.add_columns("ID", "Timestamp", "Alert", "App", "Metric", "Value")

        if api_online:
            for inc in _get_incidents():
                # Format timestamp
                ts = inc.created_at or "-"
                if len(ts) > 19:
                    ts = ts[:19]  # Trim to YYYY-MM-DD HH:MM:SS

                table.add_row(
                    str(inc.id),
                    ts,
                    str(inc.alert_id) if inc.alert_id else "-",
                    inc.app_name[:15] if len(inc.app_name) > 15 else inc.app_name,
                    inc.metric_name[:15] if len(inc.metric_name) > 15 else inc.metric_name,
                    f"{inc.value:.2f}",
                    key=str(inc.id),
                )
        else:
            for inc in mock.list_incidents(limit=50):
                ts = inc.timestamp.strftime("%Y-%m-%d %H:%M:%S")
                table.add_row(
                    str(inc.id),
                    ts,
                    str(inc.alert_id),
                    inc.app_name[:15],
                    inc.metric_name[:15],
                    f"{inc.value:.2f}",
                    key=str(inc.id),
                )

        table.cursor_type = "row"
        table.focus()
        return table

    def _detail(self) -> Static:
        """Create the detail panel placeholder."""
        return Static(
            "\n".join([
                "╔══════════════════════════════════════════╗",
                "║         🔍 Incident Details              ║",
                "╚══════════════════════════════════════════╝",
                "",
                "Select an incident to view details.",
                "",
                "─── What are Incidents? ──────────────────",
                "",
                "Incidents are created automatically when",
                "a metric value triggers an alert rule.",
                "",
                "Example flow:",
                "  1. Alert: cpu_usage > 80",
                "  2. Metric received: cpu_usage = 95",
                "  3. Condition met: 95 > 80 ✓",
                "  4. Incident created!",
                "",
                "─── Actions ──────────────────────────",
                "",
                "  \\[Enter] View full details",
                "  \\[x] Remove incident",
                "  \\[m] Go to metrics ingestion",
            ]),
            id="incidents-detail-text",
            classes="-muted",
        )

    def on_data_table_row_highlighted(self, event: DataTable.RowHighlighted) -> None:
        """Update detail panel when row is highlighted."""
        if event.data_table.id != "incidents-datatable":
            return

        row_key = event.row_key
        if row_key is None:
            return

        try:
            incident_id = int(str(row_key))
            self._update_detail(incident_id)
        except ValueError:
            pass

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        """Handle row selection."""
        if event.data_table.id != "incidents-datatable":
            return

        row_key = event.row_key
        if row_key is None:
            return

        try:
            incident_id = int(str(row_key))
            self._update_detail(incident_id)
        except ValueError:
            pass

    def _update_detail(self, incident_id: int) -> None:
        """Update the detail panel with incident info."""
        api_online = getattr(self.app, "api_online", False)
        detail = self.query_one("#incidents-detail-text", Static)

        if api_online:
            incident = api.get_incident(incident_id)
            if incident is None:
                detail.update("❌ Incident not found")
                return

            # Try to get associated alert info
            alert_info = "Unknown"
            alert_rule = "N/A"
            if incident.alert_id:
                alert = api.get_alert(incident.alert_id)
                if alert:
                    alert_info = alert.name
                    alert_rule = f"{alert.metric} {alert.operator} {alert.threshold:.2f}"

            detail.update(
                "\n".join([
                    "╔══════════════════════════════════════════╗",
                    "║         🔍 Incident Details              ║",
                    "╚══════════════════════════════════════════╝",
                    "",
                    f"  ID:        {incident.id}",
                    f"  Timestamp: {incident.created_at or '-'}",
                    "",
                    "─── Trigger Data ─────────────────────────",
                    "",
                    f"  App:       {incident.app_name}",
                    f"  Metric:    {incident.metric_name}",
                    f"  Value:     {incident.value:.4f}",
                    "",
                    "─── Associated Alert ─────────────────────",
                    "",
                    f"  Alert ID:  {incident.alert_id or '-'}",
                    f"  Name:      {alert_info}",
                    f"  Rule:      {alert_rule}",
                    "",
                    "─── Why This Happened ────────────────────",
                    "",
                    f"  The metric '{incident.metric_name}'",
                    f"  from app '{incident.app_name}'",
                    f"  had value {incident.value:.2f}",
                    f"  which triggered the rule:",
                    f"  {alert_rule}",
                ])
            )
        else:
            # Mock mode
            incident = next(
                (i for i in mock.list_incidents() if i.id == incident_id),
                None
            )
            if incident is None:
                detail.update("❌ Incident not found")
                return

            detail.update(
                "\n".join([
                    "╔══════════════════════════════════════════╗",
                    "║     🔍 Incident Details (Mock)           ║",
                    "╚══════════════════════════════════════════╝",
                    "",
                    f"  ID:        {incident.id}",
                    f"  Timestamp: {incident.timestamp}",
                    "",
                    "─── Trigger Data ─────────────────────────",
                    "",
                    f"  App:       {incident.app_name}",
                    f"  Metric:    {incident.metric_name}",
                    f"  Value:     {incident.value:.4f}",
                    f"  Alert ID:  {incident.alert_id}",
                ])
            )

    def action_view_details(self) -> None:
        """View details of selected incident."""
        table = self.query_one("#incidents-datatable", DataTable)
        row_key = table.cursor_row
        if row_key is None:
            return

        try:
            row_data = table.get_row_at(row_key)
            incident_id = int(row_data[0])
            self._update_detail(incident_id)
        except (IndexError, ValueError):
            pass

    def action_delete_incident(self) -> None:
        """Delete the selected incident."""
        api_online = getattr(self.app, "api_online", False)
        if not api_online:
            self.notify("⚠️ Cannot delete in offline mode", severity="warning")
            return

        table = self.query_one("#incidents-datatable", DataTable)
        row_key = table.cursor_row
        if row_key is None:
            self.notify("Select an incident first", severity="warning")
            return

        try:
            row_data = table.get_row_at(row_key)
            incident_id = int(row_data[0])

            if api.delete_incident(incident_id):
                self.notify(f"🗑️ Incident {incident_id} deleted")
                self.app.action_refresh()
            else:
                self.notify("❌ Failed to delete incident", severity="error")

        except (IndexError, ValueError) as e:
            self.notify(f"❌ Error: {e}", severity="error")

    def action_cursor_up(self) -> None:
        """Move cursor up."""
        try:
            table = self.query_one("#incidents-datatable", DataTable)
            table.action_cursor_up()
        except Exception:
            pass

    def action_cursor_down(self) -> None:
        """Move cursor down."""
        try:
            table = self.query_one("#incidents-datatable", DataTable)
            table.action_cursor_down()
        except Exception:
            pass

    def action_go_back(self) -> None:
        """Go back to dashboard."""
        self.app.action_go_dashboard()
