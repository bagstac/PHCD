from pathlib import Path

import typer

from phcd.config import load_config
from phcd.downloader import download_episode

app = typer.Typer(help="Prairie Home Companion episode downloader.")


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
