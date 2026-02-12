#!/usr/bin/env python3
"""Quick start example: create and configure a chatbot in code.

This example demonstrates the complete workflow using the Python API directly,
without relying on YAML configuration files.

Prerequisites:
    - A running Dify instance
    - A valid API key (console API token)
    - pip install -r requirements.txt
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.client import DifyClient
from src.models.app import AppMode, CompletionParams
from src.models.prompt import PromptVariable
from src.steps.configure_model import configure_model
from src.steps.create_app import create_app
from src.steps.design_prompt import design_prompt
from src.steps.publish_deploy import publish_app
from src.steps.test_debug import send_chat_message


def main() -> None:
    # ── Initialize client ───────────────────────────────────────────────
    client = DifyClient(
        base_url="http://localhost/console/api",
        api_key="your-api-key-here",
    )

    # ── Step 1: Create a chatbot app ────────────────────────────────────
    app = create_app(
        client,
        name="Customer Support Bot",
        mode=AppMode.CHAT,
        description="AI-powered customer support assistant",
    )
    print(f"Created app: {app.id}")

    # ── Step 2: Configure the model ─────────────────────────────────────
    configure_model(
        client,
        app_id=app.id,
        provider="openai",
        model_id="gpt-4o-mini",
        mode="chat",
        completion_params=CompletionParams(
            temperature=0.7,
            max_tokens=1024,
            top_p=0.9,
        ),
    )
    print("Model configured")

    # ── Step 3: Design the prompt ───────────────────────────────────────
    design_prompt(
        client,
        app_id=app.id,
        template=(
            "You are a helpful customer support assistant for {{company_name}}.\n"
            "Be concise, friendly, and professional.\n"
            "If you don't know the answer, say so honestly."
        ),
        variables=[
            PromptVariable(
                key="company_name",
                name="Company Name",
                type="string",
                required=True,
                default="Acme Corp",
            ),
        ],
        opening_statement="Hello! Welcome to customer support. How can I help you today?",
        suggested_questions=[
            "What are your business hours?",
            "How do I track my order?",
            "I need help with a refund",
        ],
    )
    print("Prompt configured")

    # ── Step 4: Skip knowledge base (no datasets in this example) ──────
    print("Skipping knowledge base connection (no datasets)")

    # ── Step 5: Test the app ────────────────────────────────────────────
    result = send_chat_message(
        client,
        app_id=app.id,
        query="What are your return policies?",
        inputs={"company_name": "Acme Corp"},
    )
    print(f"Test response: {result['answer']}")

    # ── Step 6: Publish ─────────────────────────────────────────────────
    published_app = publish_app(
        client,
        app_id=app.id,
        enable_site=True,
        enable_api=True,
    )
    print(f"App published! Site enabled: {published_app.enable_site}")


if __name__ == "__main__":
    main()
