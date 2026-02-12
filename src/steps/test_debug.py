"""Step 5: Test in Debug Console.

Send test messages to the application and inspect streaming responses.
Wraps ``POST /apps/{id}/completion-messages`` (SSE) and
``POST /apps/{id}/chat-messages`` from ``web/service/debug.ts``.
"""

from __future__ import annotations

import logging
import sys
from typing import Any

from src.client.dify_client import DifyClient

logger = logging.getLogger(__name__)


def send_completion_message(
    client: DifyClient,
    *,
    app_id: str,
    inputs: dict[str, Any] | None = None,
    query: str = "",
    stream: bool = True,
) -> str:
    """Send a test completion message and collect the response.

    For text-completion mode applications. Streams SSE events and
    concatenates the response text.

    Args:
        client: Authenticated Dify API client.
        app_id: Target application ID.
        inputs: Variable values to fill template placeholders.
        query: User query text.
        stream: Whether to use streaming mode.

    Returns:
        The complete response text.

    Example::

        response = send_completion_message(
            client, app_id="abc-123", query="What is Python?"
        )
        print(response)
    """
    if inputs is None:
        inputs = {}

    body: dict[str, Any] = {
        "inputs": inputs,
        "query": query,
    }

    logger.info("Sending completion message to app '%s': %s", app_id, query[:80])

    if stream:
        return _stream_response(client, f"apps/{app_id}/completion-messages", body)
    else:
        result = client.post(f"apps/{app_id}/completion-messages", body=body)
        answer = result.get("answer", "")
        logger.info("Completion response: %d chars", len(answer))
        return answer


def send_chat_message(
    client: DifyClient,
    *,
    app_id: str,
    query: str,
    inputs: dict[str, Any] | None = None,
    conversation_id: str | None = None,
    stream: bool = True,
) -> dict[str, Any]:
    """Send a test chat message and collect the response.

    For chat-mode applications. Returns both the answer and the
    conversation ID for multi-turn conversations.

    Args:
        client: Authenticated Dify API client.
        app_id: Target application ID.
        query: User message text.
        inputs: Variable values.
        conversation_id: Existing conversation ID for multi-turn.
        stream: Whether to use streaming mode.

    Returns:
        Dict with ``answer`` and ``conversation_id``.
    """
    if inputs is None:
        inputs = {}

    body: dict[str, Any] = {
        "inputs": inputs,
        "query": query,
    }
    if conversation_id:
        body["conversation_id"] = conversation_id

    logger.info("Sending chat message to app '%s': %s", app_id, query[:80])

    if stream:
        answer = _stream_response(client, f"apps/{app_id}/chat-messages", body)
        return {"answer": answer, "conversation_id": conversation_id or ""}
    else:
        result = client.post(f"apps/{app_id}/chat-messages", body=body)
        return {
            "answer": result.get("answer", ""),
            "conversation_id": result.get("conversation_id", ""),
        }


def fetch_suggested_questions(
    client: DifyClient,
    *,
    app_id: str,
    message_id: str,
) -> list[str]:
    """Fetch suggested follow-up questions for a message.

    Args:
        client: Authenticated Dify API client.
        app_id: Application ID.
        message_id: Message ID to get suggestions for.

    Returns:
        List of suggested question strings.
    """
    logger.info("Fetching suggested questions for message '%s'", message_id)
    data = client.get(f"apps/{app_id}/chat-messages/{message_id}/suggested-questions")
    return data.get("data", [])


def stop_responding(client: DifyClient, *, app_id: str, task_id: str) -> None:
    """Stop a running chat message response.

    Args:
        client: Authenticated Dify API client.
        app_id: Application ID.
        task_id: Task ID of the running response.
    """
    logger.info("Stopping response task '%s'", task_id)
    client.post(f"apps/{app_id}/chat-messages/{task_id}/stop")


def _stream_response(client: DifyClient, path: str, body: dict[str, Any]) -> str:
    """Stream SSE events and concatenate text chunks into a full response."""
    chunks: list[str] = []

    def on_data(raw: str) -> None:
        sys.stdout.write(".")
        sys.stdout.flush()

    for event in client.sse_post(path, body, on_data=on_data):
        event_type = event.get("event", "")
        if event_type in ("message", "agent_message"):
            chunk = event.get("answer", "")
            chunks.append(chunk)
        elif event_type == "message_end":
            metadata = event.get("metadata", {})
            usage = metadata.get("usage", {})
            if usage:
                logger.info(
                    "Token usage — prompt: %d, completion: %d, total: %d",
                    usage.get("prompt_tokens", 0),
                    usage.get("completion_tokens", 0),
                    usage.get("total_tokens", 0),
                )
        elif event_type == "error":
            logger.error("Stream error: %s", event.get("message", "Unknown error"))

    sys.stdout.write("\n")
    answer = "".join(chunks)
    logger.info("Stream response: %d chars", len(answer))
    return answer
