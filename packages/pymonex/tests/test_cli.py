"""Tests for CLI commands."""

from typer.testing import CliRunner

from pymonex._internal.cli import app

runner = CliRunner()


def test_help():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "銘柄スカウター" in result.stdout
