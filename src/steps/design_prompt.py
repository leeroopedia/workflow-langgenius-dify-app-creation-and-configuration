"""Step 3: Design Prompt Template.

Configure the prompt template, input variables, opening statement,
and suggested questions. This is applied as part of the model configuration
update or via the prompt template API.

Wraps ``POST /apps/{id}/model-config`` with prompt fields and
``GET /app/prompt-templates`` from ``web/service/debug.ts``.
"""

from __future__ import annotations

import logging
from typing import Any

from src.client.dify_client import DifyClient
from src.models.prompt import PromptMode, PromptTemplate, PromptVariable

logger = logging.getLogger(__name__)


def design_prompt(
    client: DifyClient,
    *,
    app_id: str,
    template: str,
    variables: list[PromptVariable] | None = None,
    opening_statement: str = "",
    suggested_questions: list[str] | None = None,
    prompt_mode: PromptMode = PromptMode.SIMPLE,
) -> dict[str, Any]:
    """Configure the prompt template for an application.

    The prompt template supports ``{{variable}}`` interpolation for dynamic
    content injection at runtime.

    Args:
        client: Authenticated Dify API client.
        app_id: Target application ID.
        template: Prompt template text with ``{{variable}}`` placeholders.
        variables: Input variable definitions for the template.
        opening_statement: Greeting message shown to users.
        suggested_questions: Pre-defined question suggestions.
        prompt_mode: ``simple`` or ``advanced`` prompt editing mode.

    Returns:
        API response confirming the update.

    Example::

        design_prompt(
            client,
            app_id="abc-123",
            template="Answer the question: {{query}}",
            variables=[PromptVariable(key="query", name="Question")],
            opening_statement="Hello! Ask me anything.",
        )
    """
    if variables is None:
        variables = []
    if suggested_questions is None:
        suggested_questions = []

    prompt_config = PromptTemplate(
        mode=prompt_mode,
        template=template,
        variables=variables,
        opening_statement=opening_statement,
        suggested_questions=suggested_questions,
    )

    body: dict[str, Any] = {
        "pre_prompt": prompt_config.template,
        "prompt_type": prompt_config.mode.value,
        "opening_statement": prompt_config.opening_statement,
        "suggested_questions": prompt_config.suggested_questions,
        "user_input_form": [
            {
                v.type: {
                    "label": v.name,
                    "variable": v.key,
                    "required": v.required,
                    "default": v.default,
                    "max_length": v.max_length,
                }
            }
            for v in prompt_config.variables
        ],
    }

    logger.info(
        "Designing prompt for app '%s': mode=%s, %d variables",
        app_id, prompt_mode.value, len(variables),
    )
    result = client.post(f"apps/{app_id}/model-config", body=body)
    logger.info("Prompt template updated")
    return result


def fetch_prompt_template(
    client: DifyClient,
    *,
    app_mode: str,
    model_mode: str,
    model_name: str,
    has_context: bool = False,
) -> dict[str, Any]:
    """Fetch the default prompt template for a given configuration.

    Args:
        client: Authenticated Dify API client.
        app_mode: Application mode (chat, completion, etc.).
        model_mode: Model mode (chat, completion).
        model_name: Model name.
        has_context: Whether a knowledge base is connected.

    Returns:
        Dict with ``chat_prompt_config``, ``completion_prompt_config``, and ``stop``.
    """
    logger.info("Fetching prompt template for %s/%s/%s", app_mode, model_mode, model_name)
    return client.get("/app/prompt-templates", params={
        "app_mode": app_mode,
        "model_mode": model_mode,
        "model_name": model_name,
        "has_context": str(has_context).lower(),
    })
