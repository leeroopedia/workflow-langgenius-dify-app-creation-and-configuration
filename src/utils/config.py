"""Configuration loading utilities.

Loads YAML configuration files and merges with environment variable overrides.
"""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any

import yaml

logger = logging.getLogger(__name__)

_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


def load_config(config_path: str | Path | None = None) -> dict[str, Any]:
    """Load workflow configuration from a YAML file.

    Resolution order:
    1. Explicit ``config_path`` argument.
    2. ``DIFY_CONFIG`` environment variable.
    3. ``config/local.yaml`` (user overrides, gitignored).
    4. ``config/default.yaml`` (checked-in defaults).

    Environment variable overrides:
    - ``DIFY_BASE_URL`` → ``dify.base_url``
    - ``DIFY_API_KEY`` → ``dify.api_key``

    Args:
        config_path: Optional explicit path to a YAML config file.

    Returns:
        Merged configuration dictionary.
    """
    if config_path is None:
        config_path = os.environ.get("DIFY_CONFIG")

    if config_path is None:
        local_path = _PROJECT_ROOT / "config" / "local.yaml"
        default_path = _PROJECT_ROOT / "config" / "default.yaml"
        config_path = local_path if local_path.exists() else default_path

    config_path = Path(config_path)
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")

    logger.info("Loading config from %s", config_path)
    with open(config_path) as f:
        config: dict[str, Any] = yaml.safe_load(f) or {}

    # Apply environment variable overrides
    env_base_url = os.environ.get("DIFY_BASE_URL")
    env_api_key = os.environ.get("DIFY_API_KEY")

    if env_base_url:
        config.setdefault("dify", {})["base_url"] = env_base_url
    if env_api_key:
        config.setdefault("dify", {})["api_key"] = env_api_key

    return config
