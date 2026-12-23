"""Read-only terminal explorer for the two voyage catalogues."""

from contextlib import closing
from pathlib import Path
import random
import sqlite3

from rich.text import Text
from textual import on
from textual.app import App, ComposeResult
from textual.containers import Horizontal, VerticalScroll
from textual.content import Content
from textual.events import Resize
from textual.widgets import Footer, Input, OptionList, Static
from textual.widgets.option_list import Option

from .db import DEFAULT_DB, TEXT_FIELDS, parse_query


class VoyageOption(Option):
    def __init__(self, row: sqlite3.Row):
        title = " ".join(row["title"].splitlines())
        super().__init__(Content.assemble((f'{row["id"]:>5}  ', "bold"), title))
        self.row = row
        # Fold once per catalogue, keeping matches within individual fields.
        self.text = "\0".join(row[name] or "" for name in TEXT_FIELDS).casefold()


def _load(path: Path) -> list[VoyageOption]:
    if not path.is_file():
        raise FileNotFoundError(f"database does not exist: {path}")
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        rows = db.execute("SELECT * FROM voyages ORDER BY id")
        if not {"id", *TEXT_FIELDS} <= {column[0] for column in rows.description}:
            raise ValueError(f"missing voyage columns in {path}")
        return [VoyageOption(row) for row in rows]


def _filter(options: list[VoyageOption], field: str, term: str) -> list[VoyageOption]:
    if not field:
        return [opt for opt in options if term in opt.text] if term else options
    if field == "id":
        return [opt for opt in options if str(opt.row["id"]) == term]
    if term == "?":
        return [opt for opt in options if not opt.row[field]]
    return [opt for opt in options if opt.row[field] and term in opt.row[field].casefold()]


def _details(row: sqlite3.Row, field: str, term: str) -> Text:
    text = Text.assemble((row["title"], "bold"), "\n")
    summary = ("start_date", "end_date", "ship_name", "flag")
    for name in dict.fromkeys((field, *summary, "route", "purpose", *TEXT_FIELDS)):
        if name in ("", "id", "title", "record_scope") or (not row[name] and name != field):
            continue
        text.append("\n" + name.replace("_", " ").capitalize() + "  ", style="bold cyan")
        value = row[name] or "—"
        text.append(" → ".join(value.splitlines()) if name == "route" else value)
        if name not in summary:
            text.append("\n")
    if term and term != "?" and field != "id":
        text.highlight_words([term], "reverse", case_sensitive=False)
    return text


class Explorer(App):
    AUTO_FOCUS = "OptionList"
    BINDINGS = [
        ("slash", "search", "Search"),
        ("d", "switch", "Database"),
        ("r", "random", "Random"),
        ("escape", "back", "Back / clear"),
        ("q", "quit", "Quit"),
    ]
    CSS = """
    Input, OptionList, VerticalScroll {
        border: round $foreground 35%;
        border-title-color: $text;
        border-subtitle-color: $text-muted;
    }
    OptionList, VerticalScroll {
        height: 1fr;
        padding: 0 1;
        scrollbar-size: 1 1;
    }
    OptionList { width: 2fr; text-wrap: nowrap; text-overflow: ellipsis; }
    VerticalScroll { width: 3fr; }
    Input:focus, OptionList:focus, VerticalScroll:focus { border: round $accent; }
    .narrow Horizontal { layout: vertical; }
    .narrow OptionList { width: 100%; }
    .narrow VerticalScroll { width: 100%; height: 2fr; }
    """

    def __init__(self, path: Path, query: str = ""):
        super().__init__()
        self.path = path.expanduser().resolve()
        self.options = _load(self.path)
        hakluyt = DEFAULT_DB.resolve()
        das = DEFAULT_DB.with_name("das.sqlite").resolve()
        self.other = {hakluyt: das, das: hakluyt}.get(self.path)
        self.initial_query = query

    def compose(self) -> ComposeResult:
        self.search_box = Input(
            self.initial_query, placeholder="Search all fields, route:Goa, flag: or #553"
        )
        self.search_box.border_subtitle = "Enter to browse"
        yield self.search_box
        with Horizontal():
            self.results = OptionList(markup=False)
            self.results.border_subtitle = "↑↓ Move  ·  Enter to read"
            yield self.results
            self.record = Static(markup=False)
            self.reader = VerticalScroll(self.record)
            yield self.reader
        yield Footer(show_command_palette=False)

    def on_resize(self, event: Resize) -> None:
        self.screen.set_class(event.size.width < 96, "narrow")

    def on_mount(self) -> None:
        self._filter_results()

    @on(Input.Changed)
    def _filter_results(self) -> None:
        self.search_box.border_title = Content(f"Voyages  ·  {self.path.name}  ·  Read only")
        self.field, self.term = parse_query(self.search_box.value)
        matches = _filter(self.options, self.field, self.term)
        self.results.border_title = f"{len(matches):,} of {len(self.options):,} voyages"
        self.results.clear_options().add_options(matches)
        if matches:
            self.results.highlighted = 0
        else:
            self.reader.border_title = "No voyages"
            self.record.update("No matches. Press / to search or Esc to clear.")

    @on(OptionList.OptionHighlighted)
    def _preview(self) -> None:
        option = self.results.highlighted_option
        if option is not None:
            row = option.row
            self.reader.border_title = f'#{row["id"]}  ·  {row["record_scope"]}'
            self.record.update(_details(row, self.field, self.term))
            self.reader.scroll_home(animate=False)

    @on(OptionList.OptionSelected)
    def _read(self) -> None:
        self.results.display = False
        self.reader.focus()

    @on(Input.Submitted)
    def _browse(self) -> None:
        self.results.display = True
        self.results.focus()

    def action_search(self) -> None:
        self.results.display = True
        self.search_box.focus()

    def action_back(self) -> None:
        if self.results.has_focus or self.search_box.has_focus:
            self.search_box.value = ""
        self._browse()

    def action_random(self) -> None:
        if self.results.option_count:
            self.results.highlighted = random.randrange(self.results.option_count)

    def check_action(self, action: str, parameters: tuple) -> bool:
        return action != "switch" or self.other is not None and self.other.is_file()

    def action_switch(self) -> None:
        try:
            self.options = _load(self.other)
        except (OSError, sqlite3.Error, ValueError) as error:
            self.notify(str(error), severity="error")
            return
        self.path, self.other = self.other, self.path
        self._browse()
        self._filter_results()
