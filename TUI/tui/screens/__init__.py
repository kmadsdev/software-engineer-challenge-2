"""
TUI Screens for SWEO Admin Dashboard
═══════════════════════════════════════════════════════════════════════════════
All available screens for the terminal user interface.
"""
from tui.screens.alerts import AlertsScreen
from tui.screens.create_alert import CreateAlertScreen
from tui.screens.dashboard import DashboardScreen
from tui.screens.database import DatabaseScreen
from tui.screens.health import HealthScreen
from tui.screens.help import HelpScreen
from tui.screens.incidents import IncidentsScreen
from tui.screens.metrics_ingest import MetricsIngestScreen

__all__ = [
    "AlertsScreen",
    "CreateAlertScreen",
    "DashboardScreen",
    "DatabaseScreen",
    "HealthScreen",
    "HelpScreen",
    "IncidentsScreen",
    "MetricsIngestScreen",
]