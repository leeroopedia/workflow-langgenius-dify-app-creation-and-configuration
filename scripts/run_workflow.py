#!/usr/bin/env python3
"""Run the complete Dify App Creation and Configuration workflow.

Executes all six steps in sequence: create app, configure model, design prompt,
connect knowledge bases, test in debug console, and publish.

Usage:
    python scripts/run_workflow.py --config config/default.yaml
    python scripts/run_workflow.py --help

Environment variables:
    DIFY_BASE_URL   Dify console API base URL
    DIFY_API_KEY    Authentication token
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.client import DifyClient
from src.models.app import AppMode, CompletionParams
from src.models.dataset import RetrievalConfig, RetrieveMethod
from src.models.prompt import PromptVariable
from src.steps.configure_model import configure_model
from src.steps.connect_knowledge import connect_knowledge_bases
from src.steps.create_app import create_app
from src.steps.design_prompt import design_prompt
from src.steps.publish_deploy import publish_app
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
    parser.add_argument(
        "--config", "-c",
        type=str,
        default=None,
        help="Path to YAML config file (default: config/default.yaml)",
    )
    parser.add_argument(
        "--step",
        type=int,
        choices=[1, 2, 3, 4, 5, 6],
        default=None,
        help="Run only a specific step (1-6). Default: run all steps.",
    )
    parser.add_argument(
        "--app-id",
        type=str,
        default=None,
        help="Existing app ID to use (skips step 1).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print configuration and exit without calling the API.",
    )
    args = parser.parse_args()

    # Load configuration
    config = load_config(args.config)
    dify_config = config.get("dify", {})
    base_url = dify_config.get("base_url", "")
    api_key = dify_config.get("api_key", "")

    if not base_url or not api_key:
        logger.error(
            "Missing dify.base_url or dify.api_key in config. "
            "Set them in config/local.yaml or via DIFY_BASE_URL / DIFY_API_KEY env vars."
        )
        sys.exit(1)

    if args.dry_run:
        logger.info("Dry run — configuration loaded successfully:")
        logger.info("  Base URL: %s", base_url)
        logger.info("  App name: %s", config.get("app", {}).get("name", "N/A"))
        logger.info("  Model: %s/%s", config.get("model", {}).get("provider"), config.get("model", {}).get("model_id"))
        sys.exit(0)

    client = DifyClient(base_url, api_key)
    app_id = args.app_id
    run_step = args.step

    # ── Step 1: Create Application ──────────────────────────────────────
    if run_step in (None, 1) and app_id is None:
        logger.info("=" * 60)
        logger.info("Step 1: Create Application")
        logger.info("=" * 60)
        app_cfg = config.get("app", {})
        app = create_app(
            client,
            name=app_cfg.get("name", "My Dify App"),
            mode=AppMode(app_cfg.get("mode", "chat")),
            description=app_cfg.get("description", ""),
            icon=app_cfg.get("icon", "🤖"),
            icon_background=app_cfg.get("icon_background", "#FFEAD5"),
        )
        app_id = app.id
        logger.info("Created app ID: %s", app_id)
    elif app_id:
        logger.info("Using existing app ID: %s", app_id)
    else:
        logger.error("No app_id provided and step 1 was skipped.")
        sys.exit(1)

    # ── Step 2: Configure Model and Parameters ──────────────────────────
    if run_step in (None, 2):
        logger.info("=" * 60)
        logger.info("Step 2: Configure Model and Parameters")
        logger.info("=" * 60)
        model_cfg = config.get("model", {})
        params = model_cfg.get("completion_params", {})
        configure_model(
            client,
            app_id=app_id,
            provider=model_cfg.get("provider", "openai"),
            model_id=model_cfg.get("model_id", "gpt-4o-mini"),
            mode=model_cfg.get("mode", "chat"),
            completion_params=CompletionParams(**params) if params else None,
        )

    # ── Step 3: Design Prompt Template ──────────────────────────────────
    if run_step in (None, 3):
        logger.info("=" * 60)
        logger.info("Step 3: Design Prompt Template")
        logger.info("=" * 60)
        prompt_cfg = config.get("prompt", {})
        variables = [
            PromptVariable(**v)
            for v in prompt_cfg.get("variables", [])
        ]
        design_prompt(
            client,
            app_id=app_id,
            template=prompt_cfg.get("template", ""),
            variables=variables,
            opening_statement=prompt_cfg.get("opening_statement", ""),
            suggested_questions=prompt_cfg.get("suggested_questions", []),
        )

    # ── Step 4: Connect Knowledge Bases ─────────────────────────────────
    if run_step in (None, 4):
        logger.info("=" * 60)
        logger.info("Step 4: Connect Knowledge Bases")
        logger.info("=" * 60)
        kb_cfg = config.get("knowledge", {})
        dataset_ids = kb_cfg.get("dataset_ids", [])
        if dataset_ids:
            retrieval_cfg = kb_cfg.get("retrieval", {})
            connect_knowledge_bases(
                client,
                app_id=app_id,
                dataset_ids=dataset_ids,
                retrieval_config=RetrievalConfig(
                    search_method=RetrieveMethod(retrieval_cfg.get("search_method", "hybrid_search")),
                    top_k=retrieval_cfg.get("top_k", 4),
                    score_threshold_enabled=retrieval_cfg.get("score_threshold_enabled", True),
                    score_threshold=retrieval_cfg.get("score_threshold", 0.5),
                    reranking_enable=retrieval_cfg.get("reranking_enable", False),
                ),
            )
        else:
            logger.info("No dataset IDs configured — skipping knowledge base connection.")

    # ── Step 5: Test in Debug Console ───────────────────────────────────
    if run_step in (None, 5):
        logger.info("=" * 60)
        logger.info("Step 5: Test in Debug Console")
        logger.info("=" * 60)
        debug_cfg = config.get("debug", {})
        test_query = debug_cfg.get("test_query", "Hello!")
        test_inputs = debug_cfg.get("test_inputs", {})
        app_mode = config.get("app", {}).get("mode", "chat")

        if app_mode == "completion":
            response = send_completion_message(
                client,
                app_id=app_id,
                query=test_query,
                inputs=test_inputs,
                stream=debug_cfg.get("stream", True),
            )
            logger.info("Response: %s", response[:200])
        else:
            result = send_chat_message(
                client,
                app_id=app_id,
                query=test_query,
                inputs=test_inputs,
                stream=debug_cfg.get("stream", True),
            )
            logger.info("Response: %s", result["answer"][:200])

    # ── Step 6: Publish and Deploy ──────────────────────────────────────
    if run_step in (None, 6):
        logger.info("=" * 60)
        logger.info("Step 6: Publish and Deploy")
        logger.info("=" * 60)
        pub_cfg = config.get("publish", {})
        app = publish_app(
            client,
            app_id=app_id,
            enable_site=pub_cfg.get("enable_site", True),
            enable_api=pub_cfg.get("enable_api", True),
        )
        logger.info("App published — site=%s, api=%s", app.enable_site, app.enable_api)

    logger.info("=" * 60)
    logger.info("Workflow complete! App ID: %s", app_id)
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
