"""Step 1: Create Application.

Create a new Dify application, duplicate an existing one, or import from DSL.
Wraps the ``POST /apps``, ``POST /apps/{id}/copy``, and ``POST /apps/imports``
endpoints from ``web/service/apps.ts``.
"""

from __future__ import annotations

import logging
from typing import Any

from src.client.dify_client import DifyClient
from src.models.app import App, AppIconType, AppMode, CreateAppRequest

logger = logging.getLogger(__name__)


def create_app(
    client: DifyClient,
    *,
    name: str,
    mode: AppMode = AppMode.CHAT,
    description: str = "",
    icon_type: AppIconType = AppIconType.EMOJI,
    icon: str = "🤖",
    icon_background: str = "#FFEAD5",
) -> App:
    """Create a new Dify application.

    Args:
        client: Authenticated Dify API client.
        name: Application name.
        mode: Application mode (chat, completion, agent-chat, advanced-chat, workflow).
        description: Optional description.
        icon_type: Icon type (emoji, image, link).
        icon: Icon value (emoji character or image file ID).
        icon_background: Hex background color for emoji icons.

    Returns:
        The created App object with its assigned ID.

    Raises:
        DifyClientError: If the API request fails.

    Example::

        app = create_app(client, name="My Chatbot", mode=AppMode.CHAT)
        print(f"Created app: {app.id}")
    """
    request = CreateAppRequest(
        name=name,
        mode=mode,
        description=description,
        icon_type=icon_type,
        icon=icon,
        icon_background=icon_background,
    )

    logger.info("Creating app '%s' with mode '%s'", name, mode.value)
    data = client.post("apps", body=request.model_dump())
    app = App(**data)
    logger.info("Created app: %s", app)
    return app


def copy_app(
    client: DifyClient,
    *,
    app_id: str,
    name: str,
    mode: AppMode,
    icon_type: AppIconType = AppIconType.EMOJI,
    icon: str = "🤖",
    icon_background: str | None = "#FFEAD5",
    description: str = "",
) -> App:
    """Duplicate an existing application.

    Args:
        client: Authenticated Dify API client.
        app_id: Source application ID to copy.
        name: Name for the duplicated app.
        mode: Application mode.
        icon_type: Icon type.
        icon: Icon value.
        icon_background: Hex background color.
        description: Optional description.

    Returns:
        The duplicated App object.
    """
    logger.info("Copying app '%s' as '%s'", app_id, name)
    data = client.post(f"apps/{app_id}/copy", body={
        "name": name,
        "mode": mode.value,
        "icon_type": icon_type.value,
        "icon": icon,
        "icon_background": icon_background,
        "description": description,
    })
    app = App(**data)
    logger.info("Copied app: %s", app)
    return app


def import_dsl(
    client: DifyClient,
    *,
    yaml_content: str | None = None,
    yaml_url: str | None = None,
    name: str | None = None,
    description: str | None = None,
) -> dict[str, Any]:
    """Import an application from a DSL (YAML) definition.

    Provide either ``yaml_content`` (inline YAML) or ``yaml_url`` (remote URL).

    Args:
        client: Authenticated Dify API client.
        yaml_content: YAML string of the DSL definition.
        yaml_url: URL pointing to a DSL YAML file.
        name: Optional override for the app name.
        description: Optional override for the description.

    Returns:
        Import response containing the new app details.
    """
    if not yaml_content and not yaml_url:
        raise ValueError("Provide either yaml_content or yaml_url")

    body: dict[str, Any] = {"mode": "yaml-content" if yaml_content else "yaml-url"}
    if yaml_content:
        body["yaml_content"] = yaml_content
    if yaml_url:
        body["yaml_url"] = yaml_url
    if name:
        body["name"] = name
    if description:
        body["description"] = description

    logger.info("Importing app from DSL")
    data = client.post("apps/imports", body=body)
    logger.info("Import result: %s", data)
    return data
