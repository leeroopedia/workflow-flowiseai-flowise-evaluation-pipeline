"""Tests for configuration loading."""

import os
import tempfile

from src.utils.config import load_config


def test_load_default_config():
    config = load_config("config/default.yaml")
    assert "flowise" in config
    assert "base_url" in config["flowise"]


def test_env_var_override():
    os.environ["FLOWISE_BASE_URL"] = "http://test:9999"
    os.environ["FLOWISE_API_KEY"] = "test-key-123"
    try:
        config = load_config("config/default.yaml")
        assert config["flowise"]["base_url"] == "http://test:9999"
        assert config["flowise"]["api_key"] == "test-key-123"
    finally:
        del os.environ["FLOWISE_BASE_URL"]
        del os.environ["FLOWISE_API_KEY"]


def test_missing_config_file():
    config = load_config("/nonexistent/path.yaml")
    assert "flowise" in config
    assert config["flowise"].get("base_url") is None or config["flowise"].get("base_url") == ""
