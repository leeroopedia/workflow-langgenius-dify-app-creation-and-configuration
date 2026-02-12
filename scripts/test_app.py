#!/usr/bin/env python3
"""Test an existing Dify application (Step 5 only).

Send a test message to an app and display the response.

Usage:
    python scripts/test_app.py --app-id abc-123 --query "Hello!"
    python scripts/test_app.py --help
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.client import DifyClient
from src.steps.test_debug import send_chat_message, send_completion_message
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
    parser.add_argument("--app-id", required=True, help="Application ID to test")
    parser.add_argument("--query", required=True, help="Test message to send")
    parser.add_argument(
        "--mode",
        choices=["chat", "completion"],
        default="chat",
        help="Application mode (default: chat)",
    )
    parser.add_argument("--no-stream", action="store_true", help="Disable streaming")
    parser.add_argument("--config", default=None, help="Path to YAML config file")
    args = parser.parse_args()

    config = load_config(args.config)
    dify_config = config.get("dify", {})
    client = DifyClient(dify_config["base_url"], dify_config["api_key"])

    if args.mode == "completion":
        response = send_completion_message(
            client,
            app_id=args.app_id,
            query=args.query,
            stream=not args.no_stream,
        )
        print(f"\nResponse:\n{response}")
    else:
        result = send_chat_message(
            client,
            app_id=args.app_id,
            query=args.query,
            stream=not args.no_stream,
        )
        print(f"\nResponse:\n{result['answer']}")


if __name__ == "__main__":
    main()
