#!/usr/bin/env python3
"""Create a single Dify application (Step 1 only).

A focused entry point for just creating an app without running the full workflow.

Usage:
    python scripts/create_app.py --name "My App" --mode chat
    python scripts/create_app.py --help
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.client import DifyClient
from src.models.app import AppMode
from src.steps.create_app import create_app
from src.utils.config import load_config

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--name", required=True, help="Application name")
    parser.add_argument(
        "--mode",
        choices=["chat", "completion", "agent-chat", "advanced-chat", "workflow"],
        default="chat",
        help="Application mode (default: chat)",
    )
    parser.add_argument("--description", default="", help="Application description")
    parser.add_argument("--config", default=None, help="Path to YAML config file")
    args = parser.parse_args()

    config = load_config(args.config)
    dify_config = config.get("dify", {})
    client = DifyClient(dify_config["base_url"], dify_config["api_key"])

    app = create_app(
        client,
        name=args.name,
        mode=AppMode(args.mode),
        description=args.description,
    )
    print(f"Created app: {app.id} ({app.name})")


if __name__ == "__main__":
    main()
