"""
Database Browser Screen - View raw database tables.
═══════════════════════════════════════════════════════════════════════════════
Features:
  - View alerts table
  - View incidents table
  - Switch between tables
  - Read-only (no CRUD)
"""
from __future__ import annotations

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, ScrollableContainer, Vertical
from textual.screen import Screen
from textual.widgets import DataTable, Rule, Static, TabbedContent, TabPane

from tui.data import api, mock


class DatabaseScreen(Screen):
    """Database browser screen - view raw MySQL tables."""

    BINDINGS = [
        Binding("1", "show_alerts", "Alerts Table", priority=True),
        Binding("2", "show_incidents", "Incidents Table", priority=True),
        Binding("up", "cursor_up", "Up", show=False),
        Binding("down", "cursor_down", "Down", show=False),
        Binding("left", "cursor_left", "Left", show=False),
        Binding("right", "cursor_right", "Right", show=False),
        Binding("escape", "go_back", "Back", show=False),
    ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.current_table = "alerts"

    def compose(self) -> ComposeResult:
        api_online = getattr(self.app, "api_online", False)

        with ScrollableContainer(id="db-container"):
            # Header
            yield self._header(api_online)
            yield Rule()

            # Table selector
            yield Static(
                "─── Tables ─── [1] alerts | [2] incidents ───────────────────────",
                classes="-accent",
            )
            yield Static(
                "[ ↑ ↓ ← → ] Navigate │ [1], [2] Switch between tables │ [r] Refresh",
                classes="-muted",
            )
            yield Static("")

            # Table container
            with Vertical(id="db-table-container"):
                yield self._alerts_table(api_online)

            # Schema info
            yield Rule()
            yield self._schema_info()

    def _header(self, api_online: bool) -> Static:
        """Create screen header."""
        status = "🟢 Connected" if api_online else "🔴 Offline"
        return Static(
            f"Database Browser  │  {status}\n"
            "View raw MySQL tables (read-only)",
            classes="screen-title",
        )

    def _alerts_table(self, api_online: bool) -> DataTable:
        """Create the alerts data table with all columns."""
        table = DataTable(zebra_stripes=True, id="db-alerts-table")
        table.add_columns(
            "id", "name", "metric", "operator", "threshold", "enabled", "created_at", "updated_at"
        )

        if api_online:
            try:
                alerts = api.list_alerts()
                for alert in alerts:
                    table.add_row(
                        str(alert.id),
                        alert.name,
                        alert.metric,
                        alert.operator,
                        str(alert.threshold),
                        "1" if alert.enabled else "0",
                        alert.created_at or "NULL",
                        alert.updated_at or "NULL",
                    )
            except api.ApiError:
                pass
        else:
            for alert in mock.list_alerts():
                table.add_row(
                    str(alert.id),
                    alert.app_name,
                    alert.metric,
                    alert.condition,
                    str(alert.threshold),
                    "1" if alert.enabled else "0",
                    "-",
                    "-",
                )

        table.cursor_type = "cell"
        table.focus()
        return table

    def _incidents_table(self, api_online: bool) -> DataTable:
        """Create the incidents data table with all columns."""
        table = DataTable(zebra_stripes=True, id="db-incidents-table")
        table.add_columns(
            "id", "alert_id", "app_name", "metric_name", "value", "created_at"
        )

        if api_online:
            try:
                incidents = api.list_incidents()
                for inc in incidents:
                    table.add_row(
                        str(inc.id),
                        str(inc.alert_id) if inc.alert_id else "NULL",
                        inc.app_name,
                        inc.metric_name,
                        str(inc.value),
                        inc.created_at or "NULL",
                    )
            except api.ApiError:
                pass
        else:
            for inc in mock.list_incidents(limit=50):
                table.add_row(
                    str(inc.id),
                    str(inc.alert_id),
                    inc.app_name,
                    inc.metric_name,
                    str(inc.value),
                    inc.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                )

        table.cursor_type = "cell"
        table.focus()
        return table

    def _schema_info(self) -> Static:
        """Show database schema information."""
        return Static(
            "\n".join([
                "╔══════════════════════════════════════════════════════════════════╗",
                "║                    📋 Database Schema                            ║",
                "╚══════════════════════════════════════════════════════════════════╝",
                "",
                "─── alerts ────────────────────────────────────────────────────────",
                "  id          BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY",
                "  name        VARCHAR(255) NOT NULL",
                "  metric      VARCHAR(255) NOT NULL",
                "  operator    VARCHAR(10) NOT NULL",
                "  threshold   DECIMAL(10,2) NOT NULL",
                "  enabled     TINYINT(1) DEFAULT 1",
                "  created_at  TIMESTAMP NULL",
                "  updated_at  TIMESTAMP NULL",
                "",
                "─── incidents ─────────────────────────────────────────────────────",
                "  id          BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY",
                "  alert_id    BIGINT UNSIGNED (FK → alerts.id)",
                "  app_name    VARCHAR(255) NOT NULL",
                "  metric_name VARCHAR(255) NOT NULL",
                "  value       DECIMAL(10,4) NOT NULL",
                "  created_at  TIMESTAMP NULL",
            ]),
            id="schema-info",
            classes="-muted",
        )

    def action_show_alerts(self) -> None:
        """Switch to alerts table."""
        if self.current_table == "alerts":
            return
        self.current_table = "alerts"
        self._refresh_table()
        self.notify("📋 Showing alerts table")

    def action_show_incidents(self) -> None:
        """Switch to incidents table."""
        if self.current_table == "incidents":
            return
        self.current_table = "incidents"
        self._refresh_table()
        self.notify("📋 Showing incidents table")

    def _refresh_table(self) -> None:
        """Refresh the current table display."""
        api_online = getattr(self.app, "api_online", False)
        container = self.query_one("#db-table-container", Vertical)

        # Remove all existing tables from the container
        for child in list(container.children):
            if isinstance(child, DataTable):
                child.remove()

        # Create new table with unique ID based on type
        if self.current_table == "alerts":
            new_table = self._alerts_table(api_online)
        else:
            new_table = self._incidents_table(api_online)

        # Use call_later to ensure removal completes first
        self.call_later(self._mount_table, container, new_table)

    def _mount_table(self, container: Vertical, table: DataTable) -> None:
        """Mount a table into the container."""
        container.mount(table)
        table.focus()

    def action_cursor_up(self) -> None:
        """Move cursor up."""
        try:
            table = self.query_one(DataTable)
            table.action_cursor_up()
        except Exception:
            pass

    def action_cursor_down(self) -> None:
        """Move cursor down."""
        try:
            table = self.query_one(DataTable)
            table.action_cursor_down()
        except Exception:
            pass

    def action_cursor_left(self) -> None:
        """Move cursor left."""
        try:
            table = self.query_one(DataTable)
            table.action_cursor_left()
        except Exception:
            pass

    def action_cursor_right(self) -> None:
        """Move cursor right."""
        try:
            table = self.query_one(DataTable)
            table.action_cursor_right()
        except Exception:
            pass

    def action_go_back(self) -> None:
        """Go back to dashboard."""
        self.app.action_go_dashboard()
