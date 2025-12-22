"""
Help Screen - Comprehensive documentation and keybindings.
═══════════════════════════════════════════════════════════════════════════════
"""
from __future__ import annotations

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import ScrollableContainer
from textual.screen import Screen
from textual.widgets import Markdown


_HELP_MD = """
# 📚 SWEO Admin - Complete Guide

Welcome to the **SWEO Admin TUI** - a modern terminal interface for managing
your observability platform.

---

## 🎮 Navigation

### Global Keys (Available Everywhere)

| Key | Action | Description |
|-----|--------|-------------|
| `d` | Dashboard | Overview of alerts and incidents |
| `a` | Alerts | Manage alert rules (create, edit, delete) |
| `i` | Incidents | View triggered incidents |
| `m` | Metrics | Send metrics to test alerts |
| `h` | Health | System status and diagnostics |
| `b` | Database | Browse raw MySQL tables |
| `?` / `F1` | Help | This help screen |
| `r` | Refresh | Reload current screen data |
| `q` | Quit | Exit the application |

### Navigation Keys

| Key | Action |
|-----|--------|
| `↑` / `↓` | Move cursor up/down |
| `←` / `→` | Move cursor left/right (in tables) |
| `Enter` | Select / Confirm |
| `Escape` | Cancel / Go back |
| `Tab` | Next field (in forms) |
| `Shift+Tab` | Previous field |

---

## 📊 Dashboard

The dashboard provides a quick overview of your system:

- **Alerts Table**: Shows all configured alert rules
- **Summary Panel**: Statistics and quick actions
- **Status Indicator**: API connection status

**Quick Actions:**
- Press `Enter` to go to Alerts screen
- Use arrow keys to browse alerts

---

## 🔔 Alerts Management

Alerts define conditions that trigger incidents when metrics exceed thresholds.

### Alert Structure

```
Name:      High CPU Usage
Metric:    cpu_usage
Operator:  >
Threshold: 80
```

This alert triggers when `cpu_usage > 80`.

### Available Actions

| Key | Action |
|-----|--------|
| `n` | Create new alert |
| `e` | Toggle enable/disable |
| `x` | Delete alert |
| `Enter` | View details |
| `↑` `↓` | Navigate list |

### Operators

| Symbol | Meaning |
|--------|---------|
| `>` | Greater than |
| `>=` | Greater than or equal |
| `<` | Less than |
| `<=` | Less than or equal |
| `=` | Equal to |
| `!=` | Not equal to |

---

## 🚨 Incidents

Incidents are automatically created when metric values trigger alert conditions.

### Incident Flow

1. **Alert configured**: `cpu_usage > 80`
2. **Metric received**: `cpu_usage = 95`
3. **Condition evaluated**: `95 > 80` ✓
4. **Incident created** with:
   - Timestamp
   - Metric value
   - App name
   - Associated alert

### Available Actions

| Key | Action |
|-----|--------|
| `Enter` | View details |
| `x` | Delete incident |
| `↑` `↓` | Navigate list |

---

## 📈 Metrics Ingestion

Send metric values to test your alert rules.

### Form Navigation

| Key | Action |
|-----|--------|
| `Tab` | Next field |
| `Shift+Tab` | Previous field |
| `Enter` | Submit form (from any input) |
| `Ctrl+S` | Submit form (from anywhere) |
| `Escape` | Cancel and go back |

### Payload Format

```json
{
  "metricName": "cpu_usage",
  "appName": "web-server-01",
  "value": 95.5
}
```

### Example Metrics

| Metric | Typical Values |
|--------|----------------|
| `cpu_usage` | 0-100 (percent) |
| `memory_percent` | 0-100 (percent) |
| `response_time` | 0-5000 (ms) |
| `error_rate` | 0-100 (percent) |
| `throughput` | 0-10000 (req/s) |

---

## 🗄️ Database Browser

View raw MySQL tables directly from the TUI.

### Available Tables

| Key | Table |
|-----|-------|
| `1` | alerts |
| `2` | incidents |

### Navigation

| Key | Action |
|-----|--------|
| `↑` `↓` | Navigate rows |
| `←` `→` | Navigate columns |
| `1` / `2` | Switch tables |
| `r` | Refresh data |

### Schema

**alerts table:**
- id, name, metric, operator, threshold, enabled, created_at, updated_at

**incidents table:**
- id, alert_id, app_name, metric_name, value, created_at

---

## 🏥 Health Status

The health screen shows system diagnostics:

- **API Status**: Connection to backend
- **Database Status**: MySQL connectivity
- **Statistics**: Alert and incident counts
- **Troubleshooting**: Common fixes

---

## 🔌 API Reference

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check |
| `GET` | `/metrics` | Prometheus metrics |
| `POST` | `/metrics/ingest` | Ingest metric |
| `GET` | `/alerts` | List all alerts |
| `GET` | `/alerts/{id}` | Get single alert |
| `POST` | `/alerts` | Create alert |
| `PUT` | `/alerts/{id}` | Update alert |
| `DELETE` | `/alerts/{id}` | Delete alert |
| `PATCH` | `/alerts/{id}/enable` | Enable alert |
| `PATCH` | `/alerts/{id}/disable` | Disable alert |
| `GET` | `/incidents` | List incidents |
| `GET` | `/incidents/{id}` | Get single incident |
| `DELETE` | `/incidents/{id}` | Delete incident |

---

## 🚀 Quick Start

### 1. Start the Backend

```bash
# From project root
docker compose up -d
```

### 2. Run Migrations

```bash
docker exec sweo-api php bin/hyperf.php migrate
```

### 3. Verify API

```bash
curl http://localhost:9501/health
```

### 4. Start the TUI

```bash
cd TUI
source .venv/bin/activate
python -m tui
```

---

## ⚙️ Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `SWEO_API_URL` | `http://localhost:9501` | API base URL |

### Custom API URL

```bash
export SWEO_API_URL='http://192.168.1.10:9501'
python -m tui
```

---

## 🎨 Theme

The TUI uses a **Tokyo Night** inspired color palette:

- Background: Dark blue-gray (#0d1117)
- Accent: Bright blue (#58a6ff)
- Success: Green (#3fb950)
- Warning: Yellow (#d29922)
- Error: Red (#f85149)

---

## 📝 Tips

1. **Use arrow keys** for smooth table navigation
2. **Press Enter** to select or confirm actions
3. **Press Escape** to cancel or go back
4. **Press r** anytime to refresh data
5. **Press ?** for help from any screen
6. **The footer** always shows available actions
7. **Press x** to delete items (not Delete key)
8. **Ctrl+S** submits forms from anywhere

---

## 🐛 Troubleshooting

### "API Offline" Message

1. Check if Docker containers are running: `docker ps`
2. View API logs: `docker logs sweo-api`
3. Verify port 9501 is accessible

### "No Module Named tui"

```bash
cd TUI
source .venv/bin/activate
pip install -e .
python -m tui
```

### Connection Refused

- Ensure API is listening on `0.0.0.0:9501`
- Check firewall settings
- Verify `SWEO_API_URL` environment variable

---

*Press `q` to quit, `d` for dashboard, or any navigation key to continue.*
"""


class HelpScreen(Screen):
    """Comprehensive help and documentation screen."""

    BINDINGS = [
        Binding("escape", "go_back", "Back", show=False),
        Binding("up", "scroll_up", "Scroll Up", show=False),
        Binding("down", "scroll_down", "Scroll Down", show=False),
        Binding("page_up", "page_up", "Page Up", show=False),
        Binding("page_down", "page_down", "Page Down", show=False),
    ]

    def compose(self) -> ComposeResult:
        with ScrollableContainer(id="help-container"):
            yield Markdown(_HELP_MD)

    def action_go_back(self) -> None:
        """Go back to dashboard."""
        self.app.action_go_dashboard()

    def action_scroll_up(self) -> None:
        """Scroll up."""
        self.query_one("#help-container").scroll_up()

    def action_scroll_down(self) -> None:
        """Scroll down."""
        self.query_one("#help-container").scroll_down()

    def action_page_up(self) -> None:
        """Page up."""
        self.query_one("#help-container").scroll_page_up()

    def action_page_down(self) -> None:
        """Page down."""
        self.query_one("#help-container").scroll_page_down()
