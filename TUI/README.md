# TUI (swe-observability-challenge)

Modern terminal UI client built with [Textual](https://textual.textualize.io/).

This first iteration runs in **offline mock mode** (no backend calls yet). Next step will be plugging in the API client.

## Run locally

From `TUI/`:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
python -m tui
```

## Run via Docker

From repo root:

```bash
docker build -t sweo-tui ./TUI
docker run --rm -it sweo-tui
```

## Key bindings

- `d`: Dashboard
- `a`: Alerts
- `i`: Incidents
- `?`: Help
- `q`: Quit
