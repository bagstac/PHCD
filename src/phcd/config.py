import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Config:
    output_dir: Path
    base_url: str


def load_config() -> Config:
    output_dir = Path(os.environ.get("PHCD_OUTPUT_DIR", Path.home() / "Downloads" / "phcd"))
    base_url = os.environ.get("PHCD_BASE_URL", "https://www.prairiehome.org")
    return Config(output_dir=output_dir, base_url=base_url)
