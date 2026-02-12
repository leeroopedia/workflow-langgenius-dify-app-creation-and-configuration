"""Unit tests for configuration loading."""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import yaml

from src.utils.config import load_config


class TestLoadConfig:
    def test_load_default_config(self) -> None:
        config = load_config(Path(__file__).resolve().parent.parent / "config" / "default.yaml")
        assert "dify" in config
        assert "app" in config
        assert "model" in config

    def test_load_explicit_path(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
            yaml.dump({"dify": {"base_url": "http://test", "api_key": "test-key"}}, f)
            path = f.name

        try:
            config = load_config(path)
            assert config["dify"]["base_url"] == "http://test"
        finally:
            os.unlink(path)

    def test_env_var_override(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
            yaml.dump({"dify": {"base_url": "http://original"}}, f)
            path = f.name

        try:
            os.environ["DIFY_BASE_URL"] = "http://override"
            os.environ["DIFY_API_KEY"] = "env-key"
            config = load_config(path)
            assert config["dify"]["base_url"] == "http://override"
            assert config["dify"]["api_key"] == "env-key"
        finally:
            os.environ.pop("DIFY_BASE_URL", None)
            os.environ.pop("DIFY_API_KEY", None)
            os.unlink(path)

    def test_missing_file_raises(self) -> None:
        try:
            load_config("/nonexistent/config.yaml")
            assert False, "Should have raised FileNotFoundError"
        except FileNotFoundError:
            pass
