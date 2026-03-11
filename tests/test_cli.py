from pathlib import Path

from typer.testing import CliRunner

from phcd.cli import app

runner = CliRunner()


def test_download_help() -> None:
    result = runner.invoke(app, ["download", "--help"])
    assert result.exit_code == 0
    assert "Download a PHC episode" in result.output
