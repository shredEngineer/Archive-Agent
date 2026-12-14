#  Copyright © 2025 Dr.-Ing. Paul Wilhelm <paul@wilhelm.dev>
#  This file is part of Archive Agent. See LICENSE for details.

import json
import logging
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from archive_agent.profile.ProfileManager import ProfileManager


@pytest.fixture
def settings(tmp_path: Path) -> Path:
    for name in ("Alpha", "Beta"):
        (tmp_path / name).mkdir()
    (tmp_path / "profile.json").write_text(json.dumps({"profile_version": 1, "profile_name": "Alpha"}))
    return tmp_path


def _cli() -> MagicMock:
    cli = MagicMock()
    cli.logger = logging.getLogger("test")
    return cli


def _stored(settings: Path) -> str:
    return json.loads((settings / "profile.json").read_text())["profile_name"]


def test_without_env_uses_profile_json(settings: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(ProfileManager.PROFILE_ENV_VAR, raising=False)
    assert ProfileManager(_cli(), settings, None).get_profile_name() == "Alpha"


def test_env_selects_profile_without_writing(settings: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(ProfileManager.PROFILE_ENV_VAR, "Beta")
    assert ProfileManager(_cli(), settings, None).get_profile_name() == "Beta"
    assert _stored(settings) == "Alpha"


def test_env_unknown_profile_fails(settings: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(ProfileManager.PROFILE_ENV_VAR, "Gamma")
    with pytest.raises(ValueError):
        ProfileManager(_cli(), settings, None)
    assert not (settings / "Gamma").exists()


def test_switch_still_writes_profile_json(settings: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(ProfileManager.PROFILE_ENV_VAR, "Alpha")
    assert ProfileManager(_cli(), settings, "Beta").get_profile_name() == "Beta"
    assert _stored(settings) == "Beta"


def test_env_profile_reads_its_own_collection(settings: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """An update under ARCHIVE_AGENT_PROFILE reads its own profile's collection while profile.json names another."""
    from archive_agent.config.ConfigManager import ConfigManager

    for name in ("Alpha", "Beta"):
        config = dict(ConfigManager.DEFAULT_CONFIG)
        config[ConfigManager.QDRANT_COLLECTION] = f"collection-{name}"
        (settings / name / "config.json").write_text(json.dumps(config))

    monkeypatch.setenv(ProfileManager.PROFILE_ENV_VAR, "Beta")
    profile = ProfileManager(_cli(), settings, None)
    config_manager = ConfigManager(_cli(), settings, profile.get_profile_name())

    assert config_manager.data[ConfigManager.QDRANT_COLLECTION] == "collection-Beta"
    assert _stored(settings) == "Alpha"
