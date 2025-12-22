# SWEO TUI — Observability Dashboard

```
╔═══════════════════════════════════════════════════════════════╗
║   ███████╗██╗    ██╗███████╗ ██████╗                          ║
║   ██╔════╝██║    ██║██╔════╝██╔═══██╗                         ║
║   ███████╗██║ █╗ ██║█████╗  ██║   ██║                         ║
║   ╚════██║██║███╗██║██╔══╝  ██║   ██║                         ║
║   ███████║╚███╔███╔╝███████╗╚██████╔╝                         ║
║   ╚══════╝ ╚══╝╚══╝ ╚══════╝ ╚═════╝    TUI Client            ║
╚═══════════════════════════════════════════════════════════════╝
```

Modern terminal UI client for the SWE Observability Challenge, built with
[Textual](https://textual.textualize.io/). Inspired by awesome TUIs like
[lazygit](https://github.com/jesseduffield/lazygit),
[k9s](https://github.com/derailed/k9s), and
[btop](https://github.com/aristocratos/btop).

---

## Features

| Screen | Description |
|--------|-------------|
| **Dashboard** | Overview with alerts table and system summary |
| **Alerts** | Full CRUD: create, view, toggle, delete alert rules |
| **Incidents** | Browse triggered incidents with timestamps |
| **Metrics Ingest** | Send custom metrics to the API |
| **Health** | System diagnostics and API status |
| **Help** | In-app documentation (press `?`) |

### Highlights

- 🎨 **Tokyo Night** inspired color theme
- ⌨️ **Arrow-key navigation** — scroll tables and lists naturally
- 📜 **Scrollable containers** — all screens support mouse wheel & keyboard
- 🔄 **Auto-detect API** — falls back to mock data when offline
- 📖 **Built-in help** — press `?` anywhere for a full guide

---

## Quick Start

### Prerequisites

Start the backend first (from repo root):

```bash
docker compose up -d
docker exec sweo-api php bin/hyperf.php migrate
```

### Run Locally

```bash
cd TUI
python -m venv .venv
source .venv/bin/activate
pip install -e .
python -m tui
```

### Run via Docker

```bash
docker build -t sweo-tui ./TUI
docker run --rm -it --network sweo sweo-tui
```

> **Tip:** Use `--network sweo` to connect to the API container.

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `SWEO_API_URL` | `http://localhost:9501` | API base URL |

---

## Key Bindings

### Global Navigation

| Key | Action |
|-----|--------|
| `d` | Go to Dashboard |
| `a` | Go to Alerts |
| `i` | Go to Incidents |
| `m` | Go to Metrics Ingest |
| `h` | Go to Health |
| `?` | Open Help screen |
| `r` | Refresh current screen |
| `q` | Quit application |

### Table Navigation

| Key | Action |
|-----|--------|
| `↑` / `↓` | Move cursor up/down |
| `Enter` | Select / confirm |
| `Page Up` / `Page Down` | Scroll pages |
| `Home` / `End` | Jump to first/last row |

### Screen-Specific Actions

| Screen | Key | Action |
|--------|-----|--------|
| Alerts | `n` | Create new alert |
| Alerts | `e` | Toggle enable/disable |
| Alerts | `Delete` | Delete selected alert |
| Incidents | `Delete` | Delete selected incident |
| Forms | `Tab` | Next field |
| Forms | `Shift+Tab` | Previous field |
| Forms | `Enter` | Submit form |
| Forms | `Escape` | Cancel |

---

## Architecture

```
TUI/
├── main.py           # Entry point
├── pyproject.toml    # Dependencies & metadata
└── tui/
    ├── __init__.py
    ├── __main__.py   # python -m tui
    ├── app.py        # Main Textual application
    ├── api.py        # HTTP client for Hyperf API
    ├── theme.tcss    # Tokyo Night CSS theme
    └── screens/
        ├── dashboard.py
        ├── alerts.py
        ├── incidents.py
        ├── metrics_ingest.py
        ├── create_alert.py
        ├── health.py
        └── help.py
```

---

## Screenshots

The TUI uses a Tokyo Night-inspired dark theme with:

- **Background:** `#0d1117`
- **Accent:** `#58a6ff`
- **Success:** `#3fb950`
- **Error:** `#f85149`
- **Warning:** `#d29922`

---

## Development

```bash
# Install in editable mode
pip install -e .

# Run directly
python -m tui

# Or via entry point
sweo-tui
```

### Requirements

- Python 3.10+
- textual >= 0.50.0
- httpx >= 0.25.0
- rich >= 13.0.0

---

## License

MIT — See [LICENSE](../LICENSE)
