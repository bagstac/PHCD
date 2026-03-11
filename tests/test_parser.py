import pytest

from phcd.parser import parse_episode_url


def test_parse_audio_tag(sample_episode_html: str) -> None:
    url = parse_episode_url(sample_episode_html)
    assert url == "https://example.com/episode-2024-01-01.mp3"


def test_parse_anchor_fallback() -> None:
    html = '<html><body><a href="https://example.com/show.mp3">Download</a></body></html>'
    assert parse_episode_url(html) == "https://example.com/show.mp3"


def test_parse_no_audio_raises() -> None:
    with pytest.raises(ValueError, match="No audio URL found"):
        parse_episode_url("<html><body><p>Nothing here</p></body></html>")
