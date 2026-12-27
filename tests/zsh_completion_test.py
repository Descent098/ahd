"""Exercise generated completions without changing the user's shell."""
import shutil
import subprocess
import sys

import pytest

from ahd import cli


@pytest.mark.skipif(not shutil.which("zsh"), reason="requires zsh")
@pytest.mark.parametrize("configured", [False, True])
def test_zsh_completion(configured, tmp_path, capsys, monkeypatch):
    """Complete commands and flags while treating macro names as literal data."""
    path = tmp_path / "ahd.yml"
    if configured:
        path.write_text("macros:\n  \"it's $(echo hello)\": {}\n")
    monkeypatch.setattr(cli, "CONFIG_FILE_PATH", str(path))
    monkeypatch.setattr(sys, "argv", ["ahd", "--zsh-completion"])
    cli.main()
    assert path.exists() == configured
    script = capsys.readouterr().out + """
compadd() { print -rl -- "$@" }
CURRENT=2
_ahd
CURRENT=3
words=(ahd docs '')
_ahd
"""
    result = subprocess.run(["zsh", "-f"], input="compdef() { :; }\n" + script,
                            text=True, capture_output=True, check=True)
    choices = result.stdout.splitlines()
    assert "docs" in choices
    assert "--api" in choices
    assert "--export" not in choices
    assert ("it's $(echo hello)" in choices) == configured
