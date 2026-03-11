from pathlib import Path

import httpx
from rich.progress import BarColumn, DownloadColumn, Progress, TextColumn, TransferSpeedColumn


def download_episode(url: str, dest: Path) -> Path:
    """Download an episode audio file to dest directory. Returns the saved file path."""
    dest.mkdir(parents=True, exist_ok=True)
    filename = url.split("/")[-1].split("?")[0] or "episode.mp3"
    output_path = dest / filename

    with httpx.stream("GET", url, follow_redirects=True) as response:
        response.raise_for_status()
        total = int(response.headers.get("content-length", 0))

        with Progress(
            TextColumn("[bold blue]{task.fields[filename]}"),
            BarColumn(),
            DownloadColumn(),
            TransferSpeedColumn(),
        ) as progress:
            task = progress.add_task("download", filename=filename, total=total or None)
            with output_path.open("wb") as f:
                for chunk in response.iter_bytes(chunk_size=8192):
                    f.write(chunk)
                    progress.update(task, advance=len(chunk))

    return output_path
