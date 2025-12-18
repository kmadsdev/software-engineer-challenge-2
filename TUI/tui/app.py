from __future__ import annotations

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal
from textual.widgets import Footer, Header, Static

from tui.screens.alerts import AlertsScreen
from tui.screens.dashboard import DashboardScreen
from tui.screens.help import HelpScreen
from tui.screens.incidents import IncidentsScreen


class SweoApp(App):
    CSS_PATH = "theme.tcss"
    TITLE = "swe-observability-challenge"
    SUB_TITLE = "TUI (offline mock mode)"

    BINDINGS = [
        Binding("d", "go_dashboard", "Dashboard"),
        Binding("a", "go_alerts", "Alerts"),
        Binding("i", "go_incidents", "Incidents"),
        Binding("?", "go_help", "Help"),
        Binding("q", "quit", "Quit"),
    ]

    def compose(self) -> ComposeResult:
        yield Header(id="header", show_clock=True)
        with Horizontal():
            with Container(id="sidebar"):
                yield Static("sweo", classes="-accent")
                yield Static(
                    "\n[d] Dashboard\n[a] Alerts\n[i] Incidents\n[?] Help\n[q] Quit",
                    classes="-muted",
                )
            with Container(id="content"):
                yield Static("Loading…", id="content-placeholder")
        yield Footer()

    def on_mount(self) -> None:
        self.push_screen(DashboardScreen())

    def _swap_screen(self, screen) -> None:
        if self.screen:
            self.pop_screen()
        self.push_screen(screen)

    def action_go_dashboard(self) -> None:
        self._swap_screen(DashboardScreen())

    def action_go_incidents(self) -> None:
        self._swap_screen(IncidentsScreen())

    def action_go_alerts(self) -> None:
        self._swap_screen(AlertsScreen())

    def action_go_help(self) -> None:
        self._swap_screen(HelpScreen())
