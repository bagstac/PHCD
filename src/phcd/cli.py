from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from phcd.catalog import SEARCH_QUERY, list_episode_files, search_episodes
from phcd.config import load_config
from phcd.downloader import download_episode

app = typer.Typer(help="Prairie Home Companion episode downloader.")
console = Console()


@app.command()
def download(
    url: str = typer.Argument(..., help="Direct audio URL or episode page URL to download."),
    output_dir: Path = typer.Option(None, "--output", "-o", help="Directory to save the file."),
) -> None:
    """Download a PHC episode."""
    config = load_config()
    dest = output_dir or config.output_dir
    typer.echo(f"Downloading: {url}")
    saved = download_episode(url, dest)
    typer.echo(f"Saved to: {saved}")


@app.command(name="list")
def list_episodes(
    query: str = typer.Option(SEARCH_QUERY, "--query", "-q", help="Archive.org search query."),
    files: bool = typer.Option(False, "--files", "-f", help="Show individual download files."),
) -> None:
    """List available Prairie Home Companion episodes from archive.org."""
    console.print(f"[bold]Searching:[/bold] {query}\n")

    episodes = search_episodes(query)
    if not episodes:
        console.print("[yellow]No episodes found.[/yellow]")
        raise typer.Exit()

    if not files:
        table = Table("Identifier", "Title", "Date", show_lines=False)
        for ep in episodes:
            table.add_row(
                ep.get("identifier", ""),
                ep.get("title", ""),
                ep.get("date", ""),
            )
        console.print(table)
        console.print(f"\n[green]{len(episodes)} episodes found.[/green]")
    else:
        for ep in episodes:
            identifier = ep.get("identifier", "")
            ep_files = list_episode_files(identifier)
            if not ep_files:
                continue
            console.print(f"\n[bold]{ep.get('title', identifier)}[/bold] ({ep.get('date', '')})")
            for f in ep_files:
                size_mb = f.size / 1_048_576
                console.print(f"  [cyan]{f.filename}[/cyan]  {f.format}  {size_mb:.1f} MB")
                console.print(f"  [dim]{f.url}[/dim]")
