import pytest

from tiza.project import config_dir


@pytest.fixture(autouse=True)
def config(tmp_path_factory, monkeypatch):
    """An empty settings folder, so tests never read the user's key or preferences."""
    libraries = config_dir() / "lib"
    home = tmp_path_factory.mktemp("config")
    monkeypatch.setenv("XDG_CONFIG_HOME", str(home))
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    folder = home / "tiza"
    folder.mkdir()
    if libraries.exists():  # this machine needs them to draw formulas
        (folder / "lib").symlink_to(libraries.resolve())
    return folder
