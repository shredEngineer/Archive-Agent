#  Copyright © 2025 Dr.-Ing. Paul Wilhelm <paul@wilhelm.dev>
#  This file is part of Archive Agent. See LICENSE for details.

import logging
import os
from pathlib import Path
from copy import deepcopy
from typing import Optional

from archive_agent.core.CliManager import CliManager

from archive_agent.util.StorageManager import StorageManager

logger = logging.getLogger(__name__)


class ProfileManager(StorageManager):
    """
    Profile manager.
    """

    PROFILE_VERSION = 'profile_version'

    PROFILE_NAME = 'profile_name'

    # Selects the profile for this one process only, without writing profile.json,
    # so that several processes can run on different profiles at the same time.
    PROFILE_ENV_VAR = 'ARCHIVE_AGENT_PROFILE'

    DEFAULT_CONFIG = {
        PROFILE_VERSION: 1,
        PROFILE_NAME: "default",
    }

    def __init__(self, cli: CliManager, settings_path: Path, profile_name: Optional[str]) -> None:
        """
        Initialize profile manager.
        :param cli: CLI manager.
        :param settings_path: Settings path.
        :param profile_name: Optional profile name to create or switch to (or "" to request prompt).
        """
        self.cli = cli
        self.override_name: Optional[str] = None

        StorageManager.__init__(
            self,
            logger=self.cli.logger,
            file_path=settings_path / "profile.json",
            default=deepcopy(self.DEFAULT_CONFIG),
        )

        available_profiles = [p.name for p in settings_path.iterdir() if p.is_dir()]

        if len(available_profiles) == 0:
            logger.info("No profiles found")
            profile_name = ""  # Request prompt

        else:
            logger.info(f"Found ({len(available_profiles)}) profile(s):")
            for profile in available_profiles:
                logger.info(f"- '{profile}'")

        if profile_name is not None:
            if profile_name == "":
                profile_name = self.cli.prompt(
                    "👉 Profile to create or switch to:",
                    is_cmd=False,
                    default=self.data[self.PROFILE_NAME],
                )
            self.data[self.PROFILE_NAME] = profile_name
            self.save()

        else:
            override_name = os.environ.get(self.PROFILE_ENV_VAR, "").strip()
            if override_name:
                if override_name not in available_profiles:
                    raise ValueError(
                        f"{self.PROFILE_ENV_VAR}='{override_name}' names no existing profile "
                        f"(found: {', '.join(sorted(available_profiles)) or 'none'})"
                    )
                self.cli.logger.info(f"Using profile '{override_name}' from {self.PROFILE_ENV_VAR} (profile.json unchanged)")
                self.override_name = override_name

    def upgrade(self) -> bool:
        """
        Upgrade data.
        :return: True if data upgraded, False otherwise.
        """
        return False

    def validate(self) -> bool:
        """
        Validate data.
        :return: True if data is valid, False otherwise.
        """
        return True

    def get_profile_name(self) -> str:
        """
        Get profile name.
        :return: Profile name:
        """
        if self.override_name is not None:
            return self.override_name
        return self.data[self.PROFILE_NAME]
