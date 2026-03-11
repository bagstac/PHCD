from pathlib import Path

import typer
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

from phcd.catalog import SEARCH_QUERY, get_title_episodes, search_titles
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
) -> None:
    """List all Prairie Home Companion episodes from archive.org, grouped by title."""
    console.print(f"[bold]Searching:[/bold] {query}\n")

    with Progress(SpinnerColumn(), TextColumn("{task.description}"), console=console) as progress:
        task = progress.add_task("Fetching titles...", total=None)
        titles = search_titles(query)
        progress.update(task, description=f"Found {len(titles)} titles. Fetching episodes...")

        if not titles:
            progress.stop()
            console.print("[yellow]No titles found.[/yellow]")
            raise typer.Exit()

        results = []
        for i, t in enumerate(titles, 1):
            identifier = t.get("identifier", "")
            progress.update(task, description=f"[{i}/{len(titles)}] {identifier}")
            result = get_title_episodes(identifier)
            if result.episodes:
                results.append(result)

    total_episodes = 0
    for result in results:
        console.print(f"[bold]{result.title}[/bold]  [dim]{result.date}[/dim]  [yellow]{result.identifier}[/yellow]")
        table = Table("Episode", "Format", "Size", "URL", show_header=True, show_lines=False, box=None, pad_edge=False)
        for ep in result.episodes:
            size_mb = f"{ep.size / 1_048_576:.1f} MB" if ep.size else "—"
            table.add_row(ep.filename, ep.format, size_mb, ep.url)
        console.print(table)
        console.print()
        total_episodes += len(result.episodes)

    console.print(f"[green]{len(results)} titles  |  {total_episodes} episodes[/green]")
