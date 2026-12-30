"""Regression tests for registering a first macro in an empty config."""
from unittest.mock import patch

import pytest
import yaml

from ahd import cli, configuration


@pytest.mark.parametrize("contents", ["", "macros:", "macros: null", "macros: {}", "other: 5"])
def test_first_registration(tmp_path, monkeypatch, contents):
    """Register without writing shell completions or running the macro."""
    path = tmp_path / "ahd.yml"
    path.write_text(contents)
    monkeypatch.setattr(cli, "CONFIG_FILE_PATH", str(path))
    monkeypatch.setattr(configuration, "CONFIG_FILE_PATH", str(path))
    monkeypatch.setattr(cli.sys, "argv", ["ahd", "register", "sample", "echo", "."])

    with patch.object(configuration, "os") as system:
        system.name = "nt"  # Skip the system-wide bash completion file.
        with pytest.raises(SystemExit) as result:
            cli.main()
    assert result.value.code in (None, 0)
    saved = yaml.safe_load(path.read_text())
    assert saved["macros"]["sample"]["command"] == "echo"
    if contents == "other: 5":
        assert saved["other"] == 5
