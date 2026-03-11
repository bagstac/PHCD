from pathlib import Path

import pytest


@pytest.fixture()
def tmp_download_dir(tmp_path: Path) -> Path:
    d = tmp_path / "downloads"
    d.mkdir()
    return d


@pytest.fixture()
def sample_episode_html() -> str:
    return """
    <html><body>
      <audio src="https://example.com/episode-2024-01-01.mp3" controls></audio>
    </body></html>
    """
