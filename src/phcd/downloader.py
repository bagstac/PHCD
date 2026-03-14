import random
import time
from pathlib import Path

import httpx
from rich.progress import BarColumn, DownloadColumn, Progress, TaskID, TextColumn, TransferSpeedColumn

# Polite delay range between consecutive downloads (seconds)
DELAY_MIN = 2.0
DELAY_MAX = 6.0

# Pause after this many downloads to avoid overloading the server
BATCH_SIZE = 50
BATCH_PAUSE = 600  # 10 minutes in seconds

# Pause on 401 Unauthorized before retrying
RATE_LIMIT_PAUSE = 900  # 15 minutes in seconds


def polite_delay() -> None:
    """Sleep a random amount between DELAY_MIN and DELAY_MAX seconds."""
    time.sleep(random.uniform(DELAY_MIN, DELAY_MAX))


def batch_pause() -> None:
    """Sleep for BATCH_PAUSE seconds after every BATCH_SIZE downloads."""
    time.sleep(BATCH_PAUSE)


def _make_progress() -> Progress:
    return Progress(
        TextColumn("[bold blue]{task.fields[filename]}"),
        BarColumn(),
        DownloadColumn(),
        TransferSpeedColumn(),
    )


def download_episode(
    url: str,
    dest: Path,
    progress: Progress | None = None,
    overall_task: TaskID | None = None,
) -> tuple[Path, bool]:
    """Download an episode audio file to dest directory.

    Returns (path, skipped) where skipped=True if the file already existed.
    """
    dest.mkdir(parents=True, exist_ok=True)
    filename = url.split("/")[-1].split("?")[0] or "episode.mp3"
    output_path = dest / filename

    if output_path.exists():
        return output_path, True

    while True:
        try:
            with httpx.stream("GET", url, follow_redirects=True) as response:
                if response.status_code == 401:
                    raise RateLimitedError()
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

            return output_path, False

        except RateLimitedError:
            raise  # let the caller handle the pause and retry


class RateLimitedError(Exception):
    """Raised when the server returns HTTP 401."""


class _nullcontext:
    """Minimal no-op context manager (backport-free)."""
    def __init__(self, val: object) -> None:
        self.val = val
    def __enter__(self) -> object:
        return self.val
    def __exit__(self, *_: object) -> None:
        pass
