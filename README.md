# PHCD — Prairie Home Companion Downloader

Download Prairie Home Companion episodes from the web archive.

## Installation

```bash
pip install -e ".[dev]"
```

## Usage

```bash
# Download an episode by URL
phcd download <episode-url>

# Show help
phcd --help
```

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Lint
ruff check src/ tests/

# Type check
mypy src/

# Tests
pytest
```
