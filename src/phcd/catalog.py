"""Search archive.org for Prairie Home Companion episodes and list their downloads."""

from dataclasses import dataclass

import internetarchive


SEARCH_QUERY = 'creator:"Minnesota Public Radio" AND title:"A Prairie Home Companion"'
AUDIO_FORMATS = {"MP3", "OGG Vorbis Audio", "FLAC", "VBR MP3"}


@dataclass
class EpisodeFile:
    identifier: str
    title: str
    date: str
    filename: str
    format: str
    size: int
    url: str


@dataclass
class Title:
    identifier: str
    title: str
    date: str
    episodes: list[EpisodeFile]


def search_titles(query: str = SEARCH_QUERY) -> list[dict[str, str]]:
    """Return a list of archive.org items matching the query."""
    results = internetarchive.search_items(
        query,
        fields=["identifier", "title", "date"],
    )
    return [dict(item) for item in results]


def get_title_episodes(identifier: str) -> Title:
    """Return a Title with all audio episode files for a single archive.org item."""
    item = internetarchive.get_item(identifier)
    title = str(item.metadata.get("title", identifier))
    date = str(item.metadata.get("date", ""))

    episodes = []
    for f in item.get_files(formats=list(AUDIO_FORMATS)):
        episodes.append(
            EpisodeFile(
                identifier=identifier,
                title=title,
                date=date,
                filename=f.name,
                format=f.format,
                size=int(f.size or 0),
                url=f"https://archive.org/download/{identifier}/{f.name}",
            )
        )
    return Title(identifier=identifier, title=title, date=date, episodes=episodes)
