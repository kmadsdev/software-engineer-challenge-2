"""
SWEO Admin TUI - Main Application
═══════════════════════════════════════════════════════════════════════════════
A modern terminal UI for managing the SWE Observability platform.
Inspired by lazygit, k9s, btop, and gh-dash.

Navigation:
  - Arrow keys to navigate within tables/lists
  - Enter/Return to select/confirm
  - Letter keys for screen navigation
  - ? for help at any time
"""
from __future__ import annotations

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal
from textual.widgets import Footer, Header, Static

from tui.data import api
from tui.screens.alerts import AlertsScreen
from tui.screens.dashboard import DashboardScreen
from tui.screens.database import DatabaseScreen
from tui.screens.health import HealthScreen
from tui.screens.help import HelpScreen
from tui.screens.incidents import IncidentsScreen
from tui.screens.metrics_ingest import MetricsIngestScreen


# ASCII art logo for branding
ASCII_LOGO = """╔═══════════════════╗
║   SWEO  Admin     ║
╚═══════════════════╝"""


class SweoApp(App):
    """SWEO Admin - Terminal UI for SWE Observability."""

    CSS_PATH = "theme.tcss"
    TITLE = "SWEO Admin"
    SUB_TITLE = "Observability Platform"

    # Global key bindings - always available
    BINDINGS = [
        # Navigation - using single letters for speed
        Binding("d", "go_dashboard", "Dashboard", priority=True),
        Binding("a", "go_alerts", "Alerts", priority=True),
        Binding("i", "go_incidents", "Incidents", priority=True),
        Binding("m", "go_metrics", "Metrics", priority=True),
        Binding("h", "go_health", "Health", priority=True),
        Binding("b", "go_database", "Database", priority=True),
        # Actions
        Binding("r", "refresh", "Refresh", priority=True),
        Binding("question_mark", "go_help", "Help", key_display="?"),
        Binding("f1", "go_help", "Help", show=False),
        # Quit
        Binding("q", "quit", "Quit", priority=True),
        Binding("ctrl+c", "quit", "Quit", show=False),
    ]

    # Track API status
    api_online: bool = False
    current_screen: str = "dashboard"

    def compose(self) -> ComposeResult:
        """Create the main application layout."""
        yield Header(show_clock=True)

        with Horizontal(id="main-container"):
            # Sidebar navigation
            with Container(id="sidebar"):
                yield Static(ASCII_LOGO, classes="ascii-logo")
                yield Static("", classes="sidebar-spacer")
                yield self._nav_menu()

            # Main content area
            with Container(id="content"):
                yield Static("Loading...", id="content-placeholder")

        # Footer with contextual help
        yield Footer()

    def _nav_menu(self) -> Static:
        """Create the navigation menu."""
        return Static(
            "\n".join([
                "─── Navigation ───",
                "",
                " \\[d] Dashboard",
                " \\[a] Alerts",
                " \\[i] Incidents",
                " \\[m] Ingest Metric",
                " \\[h] Health",
                " \\[b] Database",
                "",
                "─── Actions ──────",
                "",
                " \\[r] Refresh",
                " \\[?] Help",
                " \\[q] Quit",
                "",
                "─── Tips ─────────",
                "",
                " ↑↓  Navigate rows",
                " ←→  Navigate cols",
                " ⏎   Select/Confirm",
                " ⎋   Cancel/Back",
            ]),
            classes="sidebar-nav -muted",
        )

    def on_mount(self) -> None:
        """Initialize the application on mount."""
        self._check_api()
        self._update_status()
        self.push_screen(DashboardScreen())

    def _check_api(self) -> None:
        """Check if the API is available."""
        self.api_online = api.is_api_available()

    def _update_status(self) -> None:
        """Update the subtitle with connection status."""
        if self.api_online:
            self.sub_title = "● Connected to API"
        else:
            self.sub_title = "○ Offline Mode (Mock Data)"

    def _swap_screen(self, screen, name: str = "") -> None:
        """Swap the current screen with a new one."""
        self.current_screen = name
        if self.screen_stack:
            self.pop_screen()
        self.push_screen(screen)

    # ─── Navigation Actions ─────────────────────────────────────────────────

    def action_go_dashboard(self) -> None:
        """Navigate to Dashboard."""
        self._check_api()
        self._update_status()
        self._swap_screen(DashboardScreen(), "dashboard")

    def action_go_alerts(self) -> None:
        """Navigate to Alerts management."""
        self._check_api()
        self._update_status()
        self._swap_screen(AlertsScreen(), "alerts")

    def action_go_incidents(self) -> None:
        """Navigate to Incidents list."""
        self._check_api()
        self._update_status()
        self._swap_screen(IncidentsScreen(), "incidents")

    def action_go_metrics(self) -> None:
        """Navigate to Metrics ingestion."""
        self._check_api()
        self._update_status()
        self._swap_screen(MetricsIngestScreen(), "metrics")

    def action_go_health(self) -> None:
        """Navigate to Health status."""
        self._check_api()
        self._update_status()
        self._swap_screen(HealthScreen(), "health")

    def action_go_database(self) -> None:
        """Navigate to Database browser."""
        self._check_api()
        self._update_status()
        self._swap_screen(DatabaseScreen(), "database")

    def action_go_help(self) -> None:
        """Navigate to Help screen."""
        self._swap_screen(HelpScreen(), "help")

    def action_refresh(self) -> None:
        """Refresh the current screen."""
        self._check_api()
        self._update_status()
        self.notify("🔄 Refreshing...", timeout=1)

        # Map current screen to its class
        screen_map = {
            "dashboard": DashboardScreen,
            "alerts": AlertsScreen,
            "incidents": IncidentsScreen,
            "metrics": MetricsIngestScreen,
            "health": HealthScreen,
            "database": DatabaseScreen,
            "help": HelpScreen,
        }

        screen_class = screen_map.get(self.current_screen, DashboardScreen)
        self._swap_screen(screen_class(), self.current_screen)
