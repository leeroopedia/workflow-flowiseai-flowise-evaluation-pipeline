"""
Configuration loader.

Reads a YAML config file and merges with environment variable overrides.
"""

import os
from pathlib import Path
from typing import Any, Dict

import yaml


def load_config(config_path: str = "config/default.yaml") -> Dict[str, Any]:
    """Load pipeline configuration from a YAML file with env-var overrides.

    Environment variables take precedence over file values:

    - ``FLOWISE_BASE_URL`` overrides ``flowise.base_url``
    - ``FLOWISE_API_KEY`` overrides ``flowise.api_key``

    Args:
        config_path: Path to the YAML config file.

    Returns:
        Merged configuration dictionary.
    """
    path = Path(config_path)
    if path.exists():
        with open(path, encoding="utf-8") as fh:
            config = yaml.safe_load(fh) or {}
    else:
        config = {}

    # Ensure nested dicts exist
    config.setdefault("flowise", {})
    config.setdefault("dataset", {})
    config.setdefault("evaluation", {})
    config.setdefault("llm_grading", {})
    config.setdefault("output", {})

    # Environment variable overrides
    if os.environ.get("FLOWISE_BASE_URL"):
        config["flowise"]["base_url"] = os.environ["FLOWISE_BASE_URL"]
    if os.environ.get("FLOWISE_API_KEY"):
        config["flowise"]["api_key"] = os.environ["FLOWISE_API_KEY"]

    return config
