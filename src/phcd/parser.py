from bs4 import BeautifulSoup


def parse_episode_url(page_html: str) -> str:
    """Extract the audio download URL from a PHC episode page."""
    soup = BeautifulSoup(page_html, "html.parser")

    # Look for an <audio> tag with a src attribute
    audio = soup.find("audio")
    if audio and audio.get("src"):  # type: ignore[union-attr]
        return str(audio["src"])  # type: ignore[index]

    # Fallback: look for a direct link to an audio file
    for a in soup.find_all("a", href=True):
        href = str(a["href"])
        if any(href.endswith(ext) for ext in (".mp3", ".ogg", ".m4a", ".flac")):
            return href

    raise ValueError("No audio URL found on episode page")
