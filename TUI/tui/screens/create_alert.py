"""
Create Alert Screen - Form to create new alert rules.
═══════════════════════════════════════════════════════════════════════════════
"""
from __future__ import annotations

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import ScrollableContainer, Vertical
from textual.screen import Screen
from textual.widgets import Button, Input, Label, Rule, Select, Static

from tui.data import api


# Operator options for the select widget
OPERATORS = [
    (">", ">"),
    (">=", ">="),
    ("<", "<"),
    ("<=", "<="),
    ("=", "="),
    ("!=", "!="),
]


class CreateAlertScreen(Screen):
    """Form to create a new alert rule."""

    BINDINGS = [
        Binding("escape", "go_back", "Cancel", priority=True),
        Binding("ctrl+s", "submit", "Submit", priority=True),
        Binding("tab", "focus_next", "Next", show=False),
        Binding("shift+tab", "focus_previous", "Previous", show=False),
    ]

    def compose(self) -> ComposeResult:
        api_online = getattr(self.app, "api_online", False)

        with ScrollableContainer(id="create-alert-container"):
            yield self._header(api_online)
            yield Rule()

            if not api_online:
                yield self._offline_message()
            else:
                yield self._form()

    def _header(self, api_online: bool) -> Static:
        """Create screen header."""
        status = "🟢 Ready" if api_online else "🔴 Offline"
        return Static(
            f"Create New Alert  │  {status}\n"
            "Define a threshold rule for metric monitoring",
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
                "Cannot create alerts in offline mode.",
                "",
                "Please start the API and try again.",
                "",
                "  Press [Escape] to go back",
                "  Press [r] to refresh connection",
            ]),
            classes="panel -warning",
        )

    def _form(self) -> Vertical:
        """Create the alert form."""
        return Vertical(
            Static(
                "╔═══════════════════════════════════════════════════╗\n"
                "║         📝 New Alert Rule                         ║\n"
                "╚═══════════════════════════════════════════════════╝",
                classes="-accent",
            ),
            Static(""),

            # Name field
            Label("Alert Name:", classes="form-label"),
            Input(
                placeholder="e.g., High CPU Alert, Memory Warning",
                id="input-name",
            ),
            Static("A descriptive name for this alert rule", classes="-muted"),
            Static(""),

            # Metric field
            Label("Metric Name:", classes="form-label"),
            Input(
                placeholder="e.g., cpu_usage, memory_percent, response_time",
                id="input-metric",
            ),
            Static("The metric to monitor (must match exactly)", classes="-muted"),
            Static(""),

            # Operator field
            Label("Operator:", classes="form-label"),
            Select(
                OPERATORS,
                id="select-operator",
                prompt="Select operator",
                value=">",
            ),
            Static("Comparison operator for the threshold", classes="-muted"),
            Static(""),

            # Threshold field
            Label("Threshold Value:", classes="form-label"),
            Input(
                placeholder="e.g., 80, 1024, 500.5",
                id="input-threshold",
                type="number",
            ),
            Static("Numeric value to compare against", classes="-muted"),
            Static(""),

            # Error display
            Static("", id="form-error", classes="-error"),

            # Buttons
            Static(""),
            Button("✅ Create Alert", id="btn-create", variant="success"),
            Button("❌ Cancel", id="btn-cancel", variant="default"),
            Static(""),

            # Preview
            Static("─── Preview ──────────────────────────────────────", classes="-muted"),
            Static("", id="preview-text", classes="-highlight"),
            Static(""),

            # Help
            Static(
                "─── Tips ─────────────────────────────────────────\n"
                "  • Tab to move between fields\n"
                "  • Enter in any input to submit\n"
                "  • Ctrl+S to submit from anywhere\n"
                "  • Escape to cancel and go back\n"
                "\n"
                "─── Example Alerts ───────────────────────────\n"
                "  • High CPU: cpu_usage > 80\n"
                "  • Memory Critical: memory_percent >= 90\n"
                "  • Slow Response: response_time > 500\n"
                "  • Low Throughput: throughput < 100",
                classes="-muted",
            ),
        )

    def on_input_changed(self, event: Input.Changed) -> None:
        """Update preview when inputs change."""
        self._update_preview()

    def on_select_changed(self, event: Select.Changed) -> None:
        """Update preview when select changes."""
        self._update_preview()

    def _update_preview(self) -> None:
        """Update the preview text."""
        try:
            name = self.query_one("#input-name", Input).value.strip() or "<name>"
            metric = self.query_one("#input-metric", Input).value.strip() or "<metric>"
            operator = self.query_one("#select-operator", Select).value or ">"
            threshold = self.query_one("#input-threshold", Input).value.strip() or "<value>"

            preview = self.query_one("#preview-text", Static)
            preview.update(f'  "{name}": {metric} {operator} {threshold}')
        except Exception:
            pass

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "btn-cancel":
            self.action_go_back()
        elif event.button.id == "btn-create":
            self._create_alert()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle Enter key in input fields."""
        self._create_alert()

    def _create_alert(self) -> None:
        """Create the alert via API."""
        error_widget = self.query_one("#form-error", Static)

        # Get values
        try:
            name = self.query_one("#input-name", Input).value.strip()
            metric = self.query_one("#input-metric", Input).value.strip()
            operator = self.query_one("#select-operator", Select).value
            threshold_str = self.query_one("#input-threshold", Input).value.strip()
        except Exception as e:
            error_widget.update(f"❌ Form error: {e}")
            return

        # Validate
        if not name:
            error_widget.update("❌ Alert name is required")
            self.query_one("#input-name", Input).focus()
            return
        if not metric:
            error_widget.update("❌ Metric name is required")
            self.query_one("#input-metric", Input).focus()
            return
        if not operator:
            error_widget.update("❌ Operator is required")
            return
        if not threshold_str:
            error_widget.update("❌ Threshold value is required")
            self.query_one("#input-threshold", Input).focus()
            return

        try:
            threshold = float(threshold_str)
        except ValueError:
            error_widget.update("❌ Threshold must be a number")
            self.query_one("#input-threshold", Input).focus()
            return

        error_widget.update("")  # Clear error

        # Create alert
        try:
            alert = api.create_alert(name, metric, str(operator), threshold)
            self.notify(f"✅ Alert '{alert.name}' created (ID: {alert.id})")
            self.app.action_go_alerts()
        except api.ApiError as e:
            error_widget.update(f"❌ API Error: {e}")

    def action_go_back(self) -> None:
        """Return to alerts screen."""
        self.app.action_go_alerts()

    def action_submit(self) -> None:
        """Submit the form."""
        self._create_alert()
