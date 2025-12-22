"""
Metrics Ingest Screen - Send metrics to trigger alerts.
═══════════════════════════════════════════════════════════════════════════════
Features:
  - Form to input metric data
  - Live result display
  - Reference list of active alerts
"""
from __future__ import annotations

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, ScrollableContainer, Vertical
from textual.screen import Screen
from textual.widgets import Button, Input, Label, Rule, Static

from tui.data import api


class MetricsIngestScreen(Screen):
    """Metrics ingestion form screen."""

    BINDINGS = [
        Binding("escape", "go_back", "Back", priority=True),
        Binding("ctrl+s", "submit", "Send", priority=True),
        Binding("tab", "focus_next", "Next Field", show=False),
        Binding("shift+tab", "focus_previous", "Previous", show=False),
    ]

    def compose(self) -> ComposeResult:
        api_online = getattr(self.app, "api_online", False)

        with ScrollableContainer():
            # Header
            yield self._header(api_online)
            yield Rule()

            if not api_online:
                yield self._offline_message()
            else:
                with Horizontal(id="metrics-layout"):
                    # Left: Input form
                    with Vertical(id="ingest-form"):
                        yield self._form()

                    # Right: Result and reference
                    with Vertical(id="ingest-result"):
                        yield self._result_panel()
                        yield Rule()
                        yield self._alerts_reference()

    def _header(self, api_online: bool) -> Static:
        """Create screen header."""
        status = "🟢 Ready" if api_online else "🔴 Offline"
        return Static(
            f"Metrics Ingestion  │  {status}\n"
            "Send metric values to trigger alert evaluation",
            classes="screen-title",
        )

    def _offline_message(self) -> Static:
        """Show offline message."""
        return Static(
            "\n".join([
                "╔═══════════════════════════════════════════════════╗",
                "║         ⚠️  API OFFLINE                           ║",
                "╚═══════════════════════════════════════════════════╝",
                "",
                "Cannot ingest metrics in offline mode.",
                "",
                "The API must be running to process metrics.",
                "",
                "─── Start the Backend ────────────────────────────",
                "",
                "  docker compose up -d",
                "  docker exec sweo-api php bin/hyperf.php migrate",
                "",
                "─── Then ─────────────────────────────────────────",
                "",
                "  Press [r] to refresh and reconnect",
                "  Press [h] to check system health",
                "",
            ]),
            classes="panel -warning",
        )

    def _form(self) -> Static:
        """Create the input form."""
        return Vertical(
            Static(
                "╔═══════════════════════════════════════════╗\n"
                "║         📊 Send Metric                    ║\n"
                "╚═══════════════════════════════════════════╝",
                classes="-accent",
            ),
            Static("Fill in the fields and press Enter or click Send", classes="-muted"),
            Static(""),
            Label("Metric Name:", classes="form-label"),
            Input(
                placeholder="e.g., cpu_usage, memory_percent, response_time",
                id="input-metric",
            ),
            Label("App Name:", classes="form-label"),
            Input(
                placeholder="e.g., web-server-01, api-gateway, worker-03",
                id="input-app",
            ),
            Label("Value:", classes="form-label"),
            Input(
                placeholder="e.g., 95.5, 1024, 250",
                id="input-value",
                type="number",
            ),
            Static("", id="form-error", classes="-error"),
            Horizontal(
                Button("📤 Send Metric", id="btn-send", variant="success"),
                Button("🔙 Back", id="btn-back", variant="default"),
                id="form-buttons",
            ),
            Static(""),
            Static(
                "─── Tips ──────────────────────────────\n"
                "  • Tab to move between fields\n"
                "  • Enter in any input to send\n"
                "  • Ctrl+S to send from anywhere\n"
                "  • Check alerts reference for thresholds",
                classes="-muted",
            ),
        )

    def _result_panel(self) -> Static:
        """Create the result display panel."""
        return Static(
            "\n".join([
                "╔═══════════════════════════════════════════╗",
                "║         📋 Result                         ║",
                "╚═══════════════════════════════════════════╝",
                "",
                "Send a metric to see the result here.",
                "",
                "The response will show:",
                "  • Ingestion status",
                "  • Number of incidents created",
                "  • IDs of triggered alerts",
                "",
                "─── Example ──────────────────────────────",
                "",
                "  Metric:  cpu_usage",
                "  App:     web-server-01",
                "  Value:   95",
                "",
                "  If alert 'cpu_usage > 80' exists:",
                "  → Incident will be created!",
            ]),
            id="result-text",
            classes="panel -muted",
        )

    def _alerts_reference(self) -> Static:
        """Show enabled alerts for reference."""
        try:
            alerts = api.list_alerts()
            enabled = [a for a in alerts if a.enabled]

            if not enabled:
                return Static(
                    "─── Active Alerts (Reference) ────────────\n\n"
                    "  No enabled alerts.\n"
                    "  Create one with [a] → [n]",
                    id="alerts-ref",
                    classes="-muted",
                )

            lines = ["─── Active Alerts (Reference) ────────────", ""]
            for a in enabled[:8]:  # Show up to 8
                lines.append(f"  • {a.metric} {a.operator} {a.threshold:.1f}")
                lines.append(f"    ({a.name})")
                lines.append("")

            if len(enabled) > 8:
                lines.append(f"  ... and {len(enabled) - 8} more")

            return Static("\n".join(lines), id="alerts-ref", classes="-muted")

        except api.ApiError:
            return Static(
                "─── Active Alerts (Reference) ────────────\n\n"
                "  Could not load alerts.",
                id="alerts-ref",
                classes="-error",
            )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "btn-back":
            self.action_go_back()
        elif event.button.id == "btn-send":
            self._send_metric()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle Enter key in input fields."""
        self._send_metric()

    def _send_metric(self) -> None:
        """Send the metric to the API."""
        error_widget = self.query_one("#form-error", Static)
        result_widget = self.query_one("#result-text", Static)

        # Get values
        try:
            metric = self.query_one("#input-metric", Input).value.strip()
            app_name = self.query_one("#input-app", Input).value.strip()
            value_str = self.query_one("#input-value", Input).value.strip()
        except Exception:
            error_widget.update("❌ Form error - please refresh")
            return

        # Validate
        if not metric:
            error_widget.update("❌ Metric name is required")
            self.query_one("#input-metric", Input).focus()
            return
        if not app_name:
            error_widget.update("❌ App name is required")
            self.query_one("#input-app", Input).focus()
            return
        if not value_str:
            error_widget.update("❌ Value is required")
            self.query_one("#input-value", Input).focus()
            return

        try:
            value = float(value_str)
        except ValueError:
            error_widget.update("❌ Value must be a number")
            self.query_one("#input-value", Input).focus()
            return

        error_widget.update("")  # Clear error

        # Send metric
        try:
            result = api.ingest_metric(metric, app_name, value)

            status = result.get("status", "unknown")
            incidents_created = result.get("incidents_created", 0)
            triggered_ids = result.get("triggered_alert_ids", [])

            if incidents_created > 0:
                result_text = "\n".join([
                    "╔═══════════════════════════════════════════╗",
                    "║       🔔 ALERT TRIGGERED!                 ║",
                    "╚═══════════════════════════════════════════╝",
                    "",
                    f"  Status: {status.upper()}",
                    f"  Incidents Created: {incidents_created}",
                    f"  Triggered Alerts: {triggered_ids}",
                    "",
                    "─── Submitted Data ─────────────────────────",
                    "",
                    f"  Metric: {metric}",
                    f"  App:    {app_name}",
                    f"  Value:  {value}",
                    "",
                    "─── What Happened ──────────────────────────",
                    "",
                    "  The metric value matched one or more",
                    "  alert conditions, triggering incident(s).",
                    "",
                    "  View incidents: press [i]",
                ])
                self.notify(f"🔔 {incidents_created} incident(s) created!", severity="warning")
            else:
                result_text = "\n".join([
                    "╔═══════════════════════════════════════════╗",
                    "║       ✅ METRIC INGESTED                  ║",
                    "╚═══════════════════════════════════════════╝",
                    "",
                    f"  Status: {status.upper()}",
                    f"  Incidents Created: 0",
                    "",
                    "─── Submitted Data ─────────────────────────",
                    "",
                    f"  Metric: {metric}",
                    f"  App:    {app_name}",
                    f"  Value:  {value}",
                    "",
                    "─── What Happened ──────────────────────────",
                    "",
                    "  The metric was processed but no alert",
                    "  conditions were triggered.",
                    "",
                    "  Possible reasons:",
                    "  • Value below threshold",
                    "  • No matching alert for this metric",
                    "  • Matching alerts are disabled",
                ])
                self.notify("✅ Metric ingested successfully")

            result_widget.update(result_text)

        except api.ApiError as e:
            error_widget.update(f"❌ API Error: {e}")

    def action_go_back(self) -> None:
        """Return to dashboard."""
        self.app.action_go_dashboard()

    def action_submit(self) -> None:
        """Submit the form."""
        self._send_metric()
