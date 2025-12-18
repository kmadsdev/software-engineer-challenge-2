from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Container
from textual.screen import Screen
from textual.widgets import Markdown


_HELP_MD = """
# Help

## Key bindings
- `d` Dashboard
- `a` Alerts
- `i` Incidents
- `?` Help
- `q` Quit

## Mode
This TUI currently runs in **offline mock mode**.

Next iteration: add an API client and swap the mock adapter for real HTTP calls.
"""


class HelpScreen(Screen):
    def compose(self) -> ComposeResult:
        with Container():
            yield Markdown(_HELP_MD)
