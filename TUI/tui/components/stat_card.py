from __future__ import annotations

from dataclasses import dataclass

from textual.app import ComposeResult
from textual.containers import Container
from textual.reactive import reactive
from textual.widget import Widget
from textual.widgets import Static


@dataclass(frozen=True)
class Stat:
    label: str
    value: str
    hint: str | None = None


class StatCard(Widget):
    """A small KPI-style card with label/value (and optional hint)."""

    DEFAULT_CSS = """
    StatCard {
        height: auto;
        padding: 1 2;
        border: tall #263155;
        background: #0f1730;
    }

    StatCard > #value {
        text-style: bold;
    }

    StatCard.-primary {
        border: tall #7aa2f7;
    }

    StatCard .-muted {
        color: #96a3b2;
    }
    """

    stat: reactive[Stat | None] = reactive(None)

    def __init__(self, stat: Stat | None = None, *, id: str | None = None, classes: str | None = None):
        super().__init__(id=id, classes=classes)
        self.stat = stat

    def compose(self) -> ComposeResult:
        with Container():
            yield Static("", id="label", classes="-muted")
            yield Static("", id="value")
            yield Static("", id="hint", classes="-muted")

    def watch_stat(self, stat: Stat | None) -> None:
        label = self.query_one("#label", Static)
        value = self.query_one("#value", Static)
        hint = self.query_one("#hint", Static)

        if stat is None:
            label.update("")
            value.update("")
            hint.update("")
            return

        label.update(stat.label)
        value.update(stat.value)
        hint.update(stat.hint or "")
