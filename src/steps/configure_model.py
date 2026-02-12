"""Step 2: Configure Model and Parameters.

Update the application's LLM provider, model selection, and generation parameters.
Wraps the ``POST /apps/{id}/model-config`` endpoint from ``web/service/apps.ts``.
"""

from __future__ import annotations

import logging
from typing import Any

from src.client.dify_client import DifyClient
from src.models.app import CompletionParams, ModelConfig

logger = logging.getLogger(__name__)


def configure_model(
    client: DifyClient,
    *,
    app_id: str,
    provider: str = "openai",
    model_id: str = "gpt-4o-mini",
    mode: str = "chat",
    completion_params: CompletionParams | None = None,
    extra_config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Configure the model and generation parameters for an application.

    Args:
        client: Authenticated Dify API client.
        app_id: Target application ID.
        provider: LLM provider name (e.g. ``openai``, ``anthropic``).
        model_id: Model identifier (e.g. ``gpt-4o-mini``, ``claude-3-sonnet``).
        mode: Model mode — ``chat`` or ``completion``.
        completion_params: Generation parameters (temperature, max_tokens, etc.).
        extra_config: Additional model config fields to merge into the request body.

    Returns:
        API response confirming the update (``{"result": "success"}``).

    Example::

        configure_model(
            client,
            app_id="abc-123",
            provider="openai",
            model_id="gpt-4o",
            completion_params=CompletionParams(temperature=0.3, max_tokens=1024),
        )
    """
    if completion_params is None:
        completion_params = CompletionParams()

    model_config = ModelConfig(
        provider=provider,
        model_id=model_id,
        mode=mode,
        completion_params=completion_params,
    )

    body: dict[str, Any] = {
        "model": {
            "provider": model_config.provider,
            "name": model_config.model_id,
            "mode": model_config.mode,
            "completion_params": model_config.completion_params.model_dump(exclude_none=True),
        },
    }

    if extra_config:
        body.update(extra_config)

    logger.info(
        "Configuring model for app '%s': %s/%s (mode=%s)",
        app_id, provider, model_id, mode,
    )
    result = client.post(f"apps/{app_id}/model-config", body=body)
    logger.info("Model configuration updated: %s", result)
    return result
