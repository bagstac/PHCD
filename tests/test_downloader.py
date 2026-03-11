from pathlib import Path

import pytest
from pytest_httpx import HTTPXMock

from phcd.downloader import download_episode


def test_download_episode(tmp_download_dir: Path, httpx_mock: HTTPXMock) -> None:
    httpx_mock.add_response(
        url="https://example.com/episode.mp3",
        content=b"fake audio data",
        headers={"content-length": "15"},
    )
    result = download_episode("https://example.com/episode.mp3", tmp_download_dir)
    assert result.exists()
    assert result.name == "episode.mp3"
    assert result.read_bytes() == b"fake audio data"
