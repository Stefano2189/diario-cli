#!/usr/bin/env python3
from __future__ import annotations

import calendar
import shutil
import subprocess
from datetime import date, datetime
from pathlib import Path

import typer
from rich import box
from rich.console import Console
from rich.table import Table
from rich.text import Text


DIARIO_DIR = Path("/home/stefano/Documenti/Stefano/Diario")
DATE_FORMAT = "%Y-%m-%d"
MONTH_FORMAT = "%Y-%m"
DEFAULT_EDITOR = "nvim"
NANO_EDITOR = "nano"

COLOR = {
    "title": "#f5a97f",
    "accent": "#f5a97f",
    "text": "#cad3f5",
    "muted": "#a5adcb",
    "border": "#494d64",
    "day_name": "#c6a0f6",
    "note_day": "#a6da95",
    "today": "#f5a97f",
    "warning": "#eed49f",
    "error": "#ed8796",
    "blue": "#8aadf4",
    "empty_day": "#8087a2",
}

WEEKDAY_NAMES = ["Lun", "Mar", "Mer", "Gio", "Ven", "Sab", "Dom"]
MONTH_NAMES = [
    "",
    "Gennaio",
    "Febbraio",
    "Marzo",
    "Aprile",
    "Maggio",
    "Giugno",
    "Luglio",
    "Agosto",
    "Settembre",
    "Ottobre",
    "Novembre",
    "Dicembre",
]

app = typer.Typer(
    help="Gestisce note giornaliere Markdown nel vault Obsidian.",
    no_args_is_help=True,
)
console = Console()


def ensure_diario_dir() -> None:
    DIARIO_DIR.mkdir(parents=True, exist_ok=True)


def get_note_path(note_date: date) -> Path:
    return DIARIO_DIR / f"{note_date.strftime(DATE_FORMAT)}.md"


def get_today_note_path() -> Path:
    return get_note_path(date.today())


def note_template(note_date: date) -> str:
    note_title = note_date.strftime(DATE_FORMAT)
    return (
        f"# Diario - {note_title}\n\n"
        "## Note\n\n"
        "- \n\n"
        "## Idee\n\n"
        "- \n\n"
        "## Cose fatte\n\n"
        "- \n\n"
        "## Da fare\n\n"
        "- \n"
    )


def create_note_if_missing(note_path: Path, note_date: date) -> bool:
    ensure_diario_dir()
    if note_path.exists():
        return False
    note_path.write_text(note_template(note_date), encoding="utf-8")
    return True


def pick_editor(use_nano: bool) -> str:
    return NANO_EDITOR if use_nano else DEFAULT_EDITOR


def open_editor(file_path: Path, editor: str) -> None:
    if shutil.which(editor) is None:
        console.print(
            f"[{COLOR['error']}]Editor non trovato:[/{COLOR['error']}] "
            f"[{COLOR['text']}]{editor}[/{COLOR['text']}]"
        )
        raise typer.Exit(code=1)
    subprocess.run([editor, str(file_path)], check=False)


def parse_date(date_string: str) -> date:
    try:
        return datetime.strptime(date_string, DATE_FORMAT).date()
    except ValueError:
        console.print(
            f"[{COLOR['error']}]Formato data non valido. "
            f"Usa YYYY-MM-DD, esempio: 2026-06-13[/{COLOR['error']}]"
        )
        raise typer.Exit(code=1)


def parse_month(month_string: str) -> tuple[int, int]:
    try:
        parsed = datetime.strptime(month_string, MONTH_FORMAT)
    except ValueError:
        console.print(
            f"[{COLOR['error']}]Formato mese non valido. "
            f"Usa YYYY-MM, esempio: 2026-06[/{COLOR['error']}]"
        )
        raise typer.Exit(code=1)
    return parsed.year, parsed.month


def list_notes() -> list[Path]:
    ensure_diario_dir()
    return sorted(DIARIO_DIR.glob("*.md"), reverse=True)


def parse_note_dates() -> set[date]:
    note_dates: set[date] = set()
    for note in list_notes():
        try:
            note_dates.add(datetime.strptime(note.stem, DATE_FORMAT).date())
        except ValueError:
            continue
    return note_dates


def render_note_status(created: bool, note_path: Path) -> None:
    if created:
        console.print(
            f"[{COLOR['note_day']}]Nota creata:[/{COLOR['note_day']}] "
            f"[{COLOR['text']}]{note_path}[/{COLOR['text']}]"
        )
    else:
        console.print(
            f"[{COLOR['warning']}]Nota gia presente:[/{COLOR['warning']}] "
            f"[{COLOR['text']}]{note_path}[/{COLOR['text']}]"
        )


def create_or_open(note_date: date, use_nano: bool, edit: bool) -> Path:
    note_path = get_note_path(note_date)
    created = create_note_if_missing(note_path, note_date)
    render_note_status(created, note_path)

    if edit:
        open_editor(note_path, pick_editor(use_nano))
    return note_path


def build_day_cell(day: int, year: int, month: int, note_dates: set[date]) -> Text:
    current_day = date(year, month, day)
    is_today = current_day == date.today()
    has_note = current_day in note_dates

    if is_today:
        label = f"★{day}"
        style = f"bold {COLOR['today']}"
    elif has_note:
        label = f"✓{day}"
        style = COLOR["note_day"]
    else:
        label = str(day)
        style = COLOR["empty_day"]

    return Text(label.rjust(3), style=style)


def show_calendar(year: int, month: int) -> None:
    ensure_diario_dir()
    note_dates = parse_note_dates()
    month_matrix = calendar.Calendar(firstweekday=0).monthdayscalendar(year, month)

    table = Table(
        title=f"[{COLOR['title']}]{MONTH_NAMES[month]} {year}[/{COLOR['title']}]",
        border_style=COLOR["border"],
        header_style=f"bold {COLOR['day_name']}",
        box=box.ROUNDED,
        show_lines=False,
    )

    for day_name in WEEKDAY_NAMES:
        table.add_column(day_name, justify="center", no_wrap=True)

    for week in month_matrix:
        row: list[Text | str] = []
        for day in week:
            row.append("" if day == 0 else build_day_cell(day, year, month, note_dates))
        table.add_row(*row)

    console.print(table)
    console.print(
        f"[{COLOR['note_day']}]✓ nota presente[/{COLOR['note_day']}]    "
        f"[bold {COLOR['today']}]★ oggi[/bold {COLOR['today']}]"
    )


@app.command()
def today(
    nano: bool = typer.Option(
        False,
        "--nano",
        "-n",
        help="Apri la nota con Nano invece di Neovim/LazyVim.",
    ),
    edit: bool = typer.Option(
        True,
        "--edit/--no-edit",
        help="Apri l'editor dopo aver creato o trovato la nota.",
    ),
) -> None:
    """Crea o apre la nota di oggi."""
    create_or_open(date.today(), nano, edit)


@app.command("open")
def open_note(
    note_date: str = typer.Argument(..., help="Data della nota nel formato YYYY-MM-DD."),
    nano: bool = typer.Option(
        False,
        "--nano",
        "-n",
        help="Apri la nota con Nano invece di Neovim/LazyVim.",
    ),
    edit: bool = typer.Option(
        True,
        "--edit/--no-edit",
        help="Apri l'editor dopo aver creato o trovato la nota.",
    ),
) -> None:
    """Crea o apre una nota specifica."""
    create_or_open(parse_date(note_date), nano, edit)


@app.command("list")
def list_command() -> None:
    """Mostra le note presenti, dalla piu recente alla piu vecchia."""
    notes = list_notes()
    if not notes:
        console.print(f"[{COLOR['warning']}]Nessuna nota trovata.[/{COLOR['warning']}]")
        return

    table = Table(
        title=f"[{COLOR['title']}]Note giornaliere[/{COLOR['title']}]",
        border_style=COLOR["border"],
        header_style=f"bold {COLOR['accent']}",
        box=box.ROUNDED,
    )
    table.add_column("Data", style=COLOR["blue"], no_wrap=True)
    table.add_column("File", style=COLOR["text"])

    for note in notes:
        try:
            parsed = datetime.strptime(note.stem, DATE_FORMAT).date()
            display_date = parsed.strftime(DATE_FORMAT)
        except ValueError:
            display_date = "-"
        table.add_row(display_date, note.name)

    console.print(table)


@app.command()
def cal(
    month: str | None = typer.Argument(
        None,
        help="Mese da mostrare nel formato YYYY-MM. Se omesso, usa il mese corrente.",
    )
) -> None:
    """Mostra il calendario del mese, evidenziando i giorni con note."""
    if month is None:
        current = date.today()
        year, month_number = current.year, current.month
    else:
        year, month_number = parse_month(month)
    show_calendar(year, month_number)


@app.command("path")
def path_command() -> None:
    """Mostra la cartella dove vengono salvate le note."""
    ensure_diario_dir()
    console.print(str(DIARIO_DIR))


def main() -> None:
    app()


if __name__ == "__main__":
    main()
