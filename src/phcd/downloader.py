from pathlib import Path

import httpx
from rich.progress import BarColumn, DownloadColumn, Progress, TaskID, TextColumn, TransferSpeedColumn


def _make_progress() -> Progress:
    return Progress(
        TextColumn("[bold blue]{task.fields[filename]}"),
        BarColumn(),
        DownloadColumn(),
        TransferSpeedColumn(),
    )


def download_episode(url: str, dest: Path, progress: Progress | None = None, overall_task: TaskID | None = None) -> Path:
    """Download an episode audio file to dest directory. Returns the saved file path."""
    dest.mkdir(parents=True, exist_ok=True)
    filename = url.split("/")[-1].split("?")[0] or "episode.mp3"
    output_path = dest / filename

    with httpx.stream("GET", url, follow_redirects=True) as response:
        response.raise_for_status()
        total = int(response.headers.get("content-length", 0))

        owned = progress is None
        p = progress or _make_progress()

        with (p if owned else _nullcontext(p)):
            task = p.add_task("download", filename=filename, total=total or None)
            with output_path.open("wb") as f:
                for chunk in response.iter_bytes(chunk_size=8192):
                    f.write(chunk)
                    p.update(task, advance=len(chunk))
                    if overall_task is not None and total:
                        progress.update(overall_task, advance=len(chunk) / total)  # type: ignore[union-attr]
            p.remove_task(task)

    return output_path


class _nullcontext:
    """Minimal no-op context manager (backport-free)."""
    def __init__(self, val: object) -> None:
        self.val = val
    def __enter__(self) -> object:
        return self.val
    def __exit__(self, *_: object) -> None:
        pass
