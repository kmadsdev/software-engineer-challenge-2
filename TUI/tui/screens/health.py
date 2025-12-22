"""
Health Screen - System status and diagnostics.
═══════════════════════════════════════════════════════════════════════════════
Shows:
  - API connection status
  - Database connectivity
  - System statistics
  - Troubleshooting tips
"""
from __future__ import annotations

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, ScrollableContainer, Vertical
from textual.screen import Screen
from textual.widgets import Rule, Static

from tui.data import api


class HealthScreen(Screen):
    """System health and diagnostics screen."""

    BINDINGS = [
        Binding("r", "refresh_health", "Refresh", priority=True),
        Binding("escape", "go_back", "Back", show=False),
    ]

    def compose(self) -> ComposeResult:
        api_online = getattr(self.app, "api_online", False)

        with ScrollableContainer():
            # Header
            yield self._header(api_online)
            yield Rule()

            # Main content
            with Horizontal():
                # Left: Status panel
                with Vertical(id="health-status-panel"):
                    yield self._status_panel(api_online)

                # Right: Info panel
                with Vertical(id="health-info-panel"):
                    yield self._info_panel()

    def _header(self, api_online: bool) -> Static:
        """Create screen header."""
        status = "🟢 System Online" if api_online else "🔴 System Offline"
        return Static(
            f"System Health  │  {status}\n"
            "Press [r] to refresh status",
            classes="screen-title",
        )

    def _status_panel(self, api_online: bool) -> Static:
        """Create the status panel."""
        if not api_online:
            return Static(
                "\n".join([
                    "╔═══════════════════════════════════════════╗",
                    "║         ⚠️  SYSTEM OFFLINE                ║",
                    "╚═══════════════════════════════════════════╝",
                    "",
                    "─── Connection Status ────────────────────",
                    "",
                    "  API:      🔴 OFFLINE",
                    "  Database: ❓ UNKNOWN",
                    f"  Endpoint: {api.API_BASE_URL}",
                    "",
                    "─── Troubleshooting ──────────────────────",
                    "",
                    "  1. Start the backend:",
                    "     docker compose up -d",
                    "",
                    "  2. Run database migrations:",
                    "     docker exec sweo-api \\",
                    "       php bin/hyperf.php migrate",
                    "",
                    "  3. Verify API is running:",
                    "     curl http://localhost:9501/health",
                    "",
                    "  4. Press [r] to retry connection",
                    "",
                    "─── Expected Response ────────────────────",
                    "",
                    '  {"status":"ok","database":true,',
                    '   "timestamp":"2025-..."}',
                ]),
                id="health-status",
                classes="-error panel",
            )

        try:
            health_data = api.health()
            db_ok = health_data.database
            api_ok = health_data.status == "ok"

            # Get statistics
            try:
                alerts = api.list_alerts()
                incidents = api.list_incidents()
                alert_count = len(alerts)
                enabled_count = sum(1 for a in alerts if a.enabled)
                incident_count = len(incidents)
            except api.ApiError:
                alert_count = enabled_count = incident_count = "?"

            db_icon = "✅" if db_ok else "❌"
            api_icon = "✅" if api_ok else "⚠️"

            return Static(
                "\n".join([
                    "╔═══════════════════════════════════════════╗",
                    "║         ✅ SYSTEM ONLINE                  ║",
                    "╚═══════════════════════════════════════════╝",
                    "",
                    "─── Connection Status ────────────────────",
                    "",
                    f"  API:      {api_icon} {health_data.status.upper()}",
                    f"  Database: {db_icon} {'Connected' if db_ok else 'Disconnected'}",
                    f"  Endpoint: {api.API_BASE_URL}",
                    f"  Checked:  {health_data.timestamp}",
                    "",
                    "─── Statistics ───────────────────────────",
                    "",
                    f"  Total Alerts:   {alert_count}",
                    f"  Enabled Alerts: {enabled_count}",
                    f"  Total Incidents: {incident_count}",
                    "",
                    "─── API Endpoints ────────────────────────",
                    "",
                    "  ✓ GET  /health",
                    "  ✓ GET  /metrics",
                    "  ✓ POST /metrics/ingest",
                    "  ✓ GET  /alerts",
                    "  ✓ POST /alerts",
                    "  ✓ GET  /incidents",
                    "",
                    "─── Actions ──────────────────────────────",
                    "",
                    "  [r] Refresh health status",
                    "  [d] Go to dashboard",
                ]),
                id="health-status",
                classes="-success panel",
            )

        except api.ApiError as e:
            return Static(
                "\n".join([
                    "╔═══════════════════════════════════════════╗",
                    "║         ❌ API ERROR                      ║",
                    "╚═══════════════════════════════════════════╝",
                    "",
                    "─── Error Details ────────────────────────",
                    "",
                    f"  Error: {e}",
                    f"  Endpoint: {api.API_BASE_URL}",
                    "",
                    "─── Possible Causes ──────────────────────",
                    "",
                    "  • API server not running",
                    "  • Database connection failed",
                    "  • Network connectivity issue",
                    "  • Wrong API URL configured",
                    "",
                    "─── Resolution Steps ─────────────────────",
                    "",
                    "  1. Check Docker containers:",
                    "     docker ps",
                    "",
                    "  2. View API logs:",
                    "     docker logs sweo-api",
                    "",
                    "  3. Restart services:",
                    "     docker compose restart",
                ]),
                id="health-status",
                classes="-error panel",
            )

    def _info_panel(self) -> Static:
        """Create the information panel."""
        return Static(
            "\n".join([
                "╔═══════════════════════════════════════════╗",
                "║         📖 System Information             ║",
                "╚═══════════════════════════════════════════╝",
                "",
                "─── Architecture ─────────────────────────",
                "",
                "  Backend:  PHP 8.3 + Hyperf + Swoole",
                "  Database: MySQL 8.0",
                "  TUI:      Python + Textual",
                "",
                "─── Environment Variables ────────────────",
                "",
                "  SWEO_API_URL",
                f"    Current: {api.API_BASE_URL}",
                "    Default: http://localhost:9501",
                "",
                "─── Docker Services ──────────────────────",
                "",
                "  sweo-api     Hyperf API server",
                "  sweo-db      MySQL database",
                "  sweo-tui     This TUI (optional)",
                "",
                "─── Useful Commands ──────────────────────",
                "",
                "  # Start all services",
                "  docker compose up -d",
                "",
                "  # View logs",
                "  docker compose logs -f api",
                "",
                "  # Run migrations",
                "  docker exec sweo-api \\",
                "    php bin/hyperf.php migrate",
                "",
                "  # API quality checks (from api/)",
                "  composer test",
                "  composer analyse",
            ]),
            classes="panel -muted",
        )

    def action_refresh_health(self) -> None:
        """Refresh health status."""
        self.app._check_api()
        self.app.action_refresh()
        self.notify("🔄 Health status refreshed")

    def action_go_back(self) -> None:
        """Go back to dashboard."""
        self.app.action_go_dashboard()
