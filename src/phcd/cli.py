import time
from pathlib import Path

import typer
from rich.console import Console
from rich.progress import BarColumn, DownloadColumn, MofNCompleteColumn, Progress, SpinnerColumn, TaskProgressColumn, TextColumn, TransferSpeedColumn
from rich.table import Table

from phcd.catalog import SEARCH_QUERY, get_title_episodes, search_titles
from phcd.config import load_config
from phcd.downloader import BATCH_PAUSE, BATCH_SIZE, RATE_LIMIT_PAUSE, RateLimitedError, batch_pause, download_episode, polite_delay

app = typer.Typer(help="Prairie Home Companion episode downloader.")
console = Console()


@app.command()
def download(
    url: str = typer.Argument(None, help="Direct audio URL to download. Omit to use --all."),
    output_dir: Path = typer.Option(None, "--output", "-o", help="Directory to save files."),
    all_episodes: bool = typer.Option(False, "--all", "-a", help="Download every episode found by the search."),
    query: str = typer.Option(SEARCH_QUERY, "--query", "-q", help="Archive.org search query (used with --all)."),
) -> None:
    """Download one or all Prairie Home Companion episodes."""
    config = load_config()

    if not all_episodes and not url:
        console.print("[red]Provide a URL or use --all to download everything.[/red]")
        raise typer.Exit(code=1)

    # Resolve destination — prompt if not given
    if output_dir is None:
        default = str(config.output_dir)
        raw = typer.prompt(f"Download location", default=default)
        output_dir = Path(raw)

    if not all_episodes:
        with Progress(
            TextColumn("[bold blue]{task.fields[filename]}"),
            BarColumn(),
            DownloadColumn(),
            TransferSpeedColumn(),
            console=console,
        ) as progress:
            saved, skipped = download_episode(url, output_dir, progress=progress)  # type: ignore[arg-type]
        if skipped:
            console.print(f"[yellow]Already exists, skipped:[/yellow] {saved}")
        else:
            console.print(f"[green]Saved:[/green] {saved}")
        return

    # --all: fetch catalog then download every episode
    with Progress(SpinnerColumn(), TextColumn("{task.description}"), console=console) as progress:
        task = progress.add_task("Fetching episode catalog...", total=None)
        titles = search_titles(query)
        progress.update(task, description=f"Found {len(titles)} titles. Resolving episodes...")
        all_files = []
        for i, t in enumerate(titles, 1):
            identifier = t.get("identifier", "")
            progress.update(task, description=f"[{i}/{len(titles)}] {identifier}")
            result = get_title_episodes(identifier)
            all_files.extend(result.episodes)

    if not all_files:
        console.print("[yellow]No episodes found.[/yellow]")
        raise typer.Exit()

    console.print(f"\nFound [bold]{len(all_files)}[/bold] episodes. Saving to [cyan]{output_dir}[/cyan]\n")

    with Progress(
        TextColumn("[bold blue]{task.fields[filename]}"),
        BarColumn(),
        DownloadColumn(),
        TransferSpeedColumn(),
        TextColumn("  "),
        MofNCompleteColumn(),
        TaskProgressColumn(),
        console=console,
    ) as progress:
        overall = progress.add_task("Total", filename="Overall", total=len(all_files))
        downloaded = 0
        for i, ep in enumerate(all_files):
            while True:
                try:
                    saved, skipped = download_episode(ep.url, output_dir, progress=progress)
                    break
                except RateLimitedError:
                    console.print(
                        f"\n  [bold red]401 Unauthorized:[/bold red] rate limited. "
                        f"Pausing {RATE_LIMIT_PAUSE // 60} minutes before retrying...\n"
                    )
                    time.sleep(RATE_LIMIT_PAUSE)
            progress.advance(overall)
            if skipped:
                console.print(f"  [yellow]~[/yellow] {saved.name} [dim](already exists, skipped)[/dim]")
            else:
                console.print(f"  [green]✓[/green] {saved.name}")
                downloaded += 1
                is_last = i == len(all_files) - 1
                if not is_last:
                    if downloaded % BATCH_SIZE == 0:
                        console.print(
                            f"\n  [bold yellow]Batch pause:[/bold yellow] {downloaded} downloads complete. "
                            f"Waiting {BATCH_PAUSE // 60} minutes before continuing...\n"
                        )
                        batch_pause()
                    else:
                        polite_delay()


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
