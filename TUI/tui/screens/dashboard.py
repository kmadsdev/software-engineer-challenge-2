"""
Dashboard Screen - Overview of the observability platform.
═══════════════════════════════════════════════════════════════════════════════
Shows:
  - Recent alerts with status
  - Summary statistics
  - Quick access to all features
"""
from __future__ import annotations

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, ScrollableContainer, Vertical
from textual.screen import Screen
from textual.widgets import DataTable, Rule, Static

from tui.data import api, mock


def _get_alerts():
    """Fetch alerts from API or fallback to mock."""
    try:
        return api.list_alerts()
    except api.ApiError:
        return mock.list_alerts()


def _get_incidents():
    """Fetch incidents from API or fallback to mock."""
    try:
        return api.list_incidents()
    except api.ApiError:
        return mock.list_incidents()


class DashboardScreen(Screen):
    """Main dashboard showing system overview."""

    BINDINGS = [
        Binding("enter", "select_alert", "View Alert", show=True),
        Binding("up", "cursor_up", "Up", show=False),
        Binding("down", "cursor_down", "Down", show=False),
    ]

    def compose(self) -> ComposeResult:
        api_online = getattr(self.app, "api_online", False)

        with ScrollableContainer(id="dash-container"):
            # Header section
            yield self._header(api_online)
            yield Rule()

            # Main content
            with Horizontal(id="dash-main"):
                # Left: Alerts table
                with Vertical(id="dash-alerts"):
                    yield Static("📊 Recent Alerts", classes="-accent")
                    yield Static(
                        "Use ↑↓ to navigate, Enter to view details, [a] for full alerts screen",
                        classes="-muted",
                    )
                    yield self._alerts_table(api_online)

                # Right: Summary panel
                with Vertical(id="dash-summary"):
                    yield self._summary_panel(api_online)

    def _header(self, api_online: bool) -> Static:
        """Create the dashboard header."""
        status = "🟢 API Connected" if api_online else "🔴 Offline Mode"
        return Static(
            f"Dashboard Overview  │  {status}\n"
            "Press \\[?] for help, \\[r] to refresh",
            classes="screen-title",
        )

    def _alerts_table(self, api_online: bool) -> DataTable:
        """Create the alerts data table."""
        table = DataTable(zebra_stripes=True, id="dash-alerts-table")
        table.add_columns("ID", "Name", "Metric", "Operator", "Threshold", "Status")

        if api_online:
            for alert in _get_alerts()[:15]:  # Show top 15
                status = "✅ ON" if alert.enabled else "⭕ OFF"
                status_style = "green" if alert.enabled else "dim"
                table.add_row(
                    str(alert.id),
                    alert.name[:20],
                    alert.metric[:15],
                    alert.operator,
                    f"{alert.threshold:.1f}",
                    status,
                    key=str(alert.id),
                )
        else:
            for alert in mock.list_alerts()[:15]:
                status = "✅ ON" if alert.enabled else "⭕ OFF"
                table.add_row(
                    str(alert.id),
                    alert.app_name[:20],
                    alert.metric[:15],
                    alert.condition,
                    f"{alert.threshold:.1f}",
                    status,
                    key=str(alert.id),
                )

        table.cursor_type = "row"
        table.focus()
        return table

    def _summary_panel(self, api_online: bool) -> Static:
        """Create the summary statistics panel."""
        if api_online:
            try:
                alerts = _get_alerts()
                incidents = _get_incidents()
            except Exception:
                alerts = []
                incidents = []
        else:
            alerts = mock.list_alerts()
            incidents = mock.list_incidents(limit=100)

        total_alerts = len(alerts)
        enabled = sum(1 for a in alerts if a.enabled)
        disabled = total_alerts - enabled
        total_incidents = len(incidents)

        # Calculate incident distribution by app
        by_app: dict[str, int] = {}
        for inc in incidents:
            app = getattr(inc, "app_name", "unknown")
            by_app[app] = by_app.get(app, 0) + 1

        top_apps = sorted(by_app.items(), key=lambda x: x[1], reverse=True)[:5]
        top_lines = "\n".join([f"  • {app}: {count}" for app, count in top_apps])
        if not top_lines:
            top_lines = "  (no incidents)"

        return Static(
            "\n".join([
                "╔══════════════════════════╗",
                "║     📈 Statistics        ║",
                "╚══════════════════════════╝",
                "",
                "─── Alerts ───────────────",
                f"  Total:    {total_alerts}",
                f"  Enabled:  {enabled} ✅",
                f"  Disabled: {disabled} ⭕",
                "",
                "─── Incidents ────────────",
                f"  Total:    {total_incidents}",
                "",
                "─── Top Apps (incidents) ─",
                top_lines,
                "",
                "─── Quick Actions ────────",
                "  \\[a] Manage Alerts",
                "  \\[i] View Incidents",
                "  \\[m] Ingest Metric",
                "  \\[h] System Health",
                "  \\[b] Database Browser",
                "  \\[?] Help / Docs",
            ]),
            classes="panel",
        )

    def action_select_alert(self) -> None:
        """Navigate to alerts screen when Enter is pressed."""
        self.app.action_go_alerts()

    def action_cursor_up(self) -> None:
        """Move cursor up in table."""
        try:
            table = self.query_one("#dash-alerts-table", DataTable)
            table.action_cursor_up()
        except Exception:
            pass

    def action_cursor_down(self) -> None:
        """Move cursor down in table."""
        try:
            table = self.query_one("#dash-alerts-table", DataTable)
            table.action_cursor_down()
        except Exception:
            pass
