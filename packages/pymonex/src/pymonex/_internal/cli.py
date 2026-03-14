"""CLI for pymonex — Rich table output mirroring 銘柄スカウター views."""

from __future__ import annotations

import typer
from rich.console import Console
from rich.table import Table

from pymonex import Scouter

app = typer.Typer(
    name="pymonex",
    help="Monex 銘柄スカウター CLI — Japanese stock analysis data",
    no_args_is_help=True,
)
console = Console()


def _get_scouter() -> Scouter:
    s = Scouter()
    if not s.restore_session():
        console.print("[red]Not logged in.[/red] Run [bold]pymonex login[/bold] first.")
        raise typer.Exit(1)
    return s


@app.command()
def login(headless: bool = typer.Option(False, help="Run browser in headless mode")) -> None:
    """Open browser for Monex passkey authentication."""
    s = Scouter()
    console.print("Opening browser for Monex login...")
    console.print("Complete passkey authentication in the browser window.")
    s.login(headless=headless)
    console.print("[green]Login successful![/green] Session saved.")


@app.command()
def financials(
    code: str = typer.Argument(help="Stock code (e.g., 7203)"),
    quarterly: bool = typer.Option(False, "--quarterly", "-q", help="Show quarterly data"),
    cumulative: bool = typer.Option(False, "--cumulative", "-c", help="Show cumulative quarterly"),
) -> None:
    """通期/四半期業績推移 — Financial performance."""
    s = _get_scouter()
    if quarterly:
        df = s.quarterly(code, cumulative=cumulative)
    else:
        df = s.financials(code)
    _print_df(df, f"{'四半期' if quarterly else '通期'}業績推移 — {code}")


@app.command()
def segments(code: str = typer.Argument(help="Stock code")) -> None:
    """セグメント業績 — Segment breakdown."""
    s = _get_scouter()
    df = s.segments(code)
    _print_df(df, f"セグメント業績 — {code}")


@app.command()
def dividends(code: str = typer.Argument(help="Stock code")) -> None:
    """配当・株主還元 — Dividend history."""
    s = _get_scouter()
    df = s.dividends(code)
    _print_df(df, f"配当・株主還元 — {code}")


@app.command()
def analyst(code: str = typer.Argument(help="Stock code")) -> None:
    """アナリスト予想 — Analyst consensus."""
    s = _get_scouter()
    df = s.analyst(code)
    _print_df(df, f"アナリスト予想 — {code}")


@app.command()
def valuation(code: str = typer.Argument(help="Stock code")) -> None:
    """株価指標 — PER/PBR/EV/EBITDA."""
    s = _get_scouter()
    df = s.valuation(code)
    _print_df(df, f"株価指標 — {code}")


@app.command()
def karte(code: str = typer.Argument(help="Stock code")) -> None:
    """銘柄カルテ — Stock health summary."""
    s = _get_scouter()
    df = s.karte(code)
    _print_df(df, f"銘柄カルテ — {code}")


@app.command()
def search(query: str = typer.Argument(help="Stock name or code")) -> None:
    """Search stocks by name or code."""
    console.print(f"Searching for: {query}")
    # TODO: implement search result display
    raise NotImplementedError("TODO")


def _print_df(df, title: str) -> None:
    """Print a pandas DataFrame as a Rich table."""
    if df.empty:
        console.print(f"[dim]{title}: データなし[/dim]")
        return

    table = Table(title=title, show_lines=True)

    for col in df.columns:
        table.add_column(str(col), justify="right" if df[col].dtype in ("float64", "int64") else "left")

    for _, row in df.iterrows():
        table.add_row(*[str(v) if v is not None else "" for v in row])

    console.print(table)
