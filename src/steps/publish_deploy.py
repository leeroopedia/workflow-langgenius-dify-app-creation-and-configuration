"""Step 6: Publish and Deploy.

Enable the web app interface and/or API access, configure rate limiting,
and manage access tokens.
Wraps ``POST /apps/{id}/site-enable``, ``POST /apps/{id}/api-enable``,
and related endpoints from ``web/service/apps.ts``.
"""

from __future__ import annotations

import logging
from typing import Any

from src.client.dify_client import DifyClient
from src.models.app import App, SiteConfig

logger = logging.getLogger(__name__)


def publish_app(
    client: DifyClient,
    *,
    app_id: str,
    enable_site: bool = True,
    enable_api: bool = True,
    site_config: SiteConfig | None = None,
) -> App:
    """Publish an application for end-user access.

    Enables the web interface and/or API endpoint. Optionally configures
    the public site branding.

    Args:
        client: Authenticated Dify API client.
        app_id: Target application ID.
        enable_site: Enable the public web app interface.
        enable_api: Enable the REST API endpoint.
        site_config: Optional site configuration for branding.

    Returns:
        Updated App object reflecting the published state.

    Example::

        app = publish_app(client, app_id="abc-123", enable_site=True, enable_api=True)
        print(f"Web app URL: {app.site['access_token']}")
    """
    result_data: dict[str, Any] = {}

    if enable_site:
        logger.info("Enabling web interface for app '%s'", app_id)
        result_data = client.post(
            f"apps/{app_id}/site-enable",
            body={"enable_site": True},
        )

    if enable_api:
        logger.info("Enabling API access for app '%s'", app_id)
        result_data = client.post(
            f"apps/{app_id}/api-enable",
            body={"enable_api": True},
        )

    if site_config:
        logger.info("Updating site configuration for app '%s'", app_id)
        config_body = {
            k: v for k, v in site_config.model_dump().items() if v
        }
        if config_body:
            result_data = client.post(
                f"apps/{app_id}/site",
                body=config_body,
            )

    app = App(**result_data) if result_data else _fetch_app(client, app_id)
    logger.info("App published: site=%s, api=%s", app.enable_site, app.enable_api)
    return app


def update_rate_limit(
    client: DifyClient,
    *,
    app_id: str,
    api_rpm: int = 60,
    api_rph: int = 3600,
) -> dict[str, Any]:
    """Configure API rate limiting for the application.

    Args:
        client: Authenticated Dify API client.
        app_id: Target application ID.
        api_rpm: Maximum API requests per minute.
        api_rph: Maximum API requests per hour.

    Returns:
        API response confirming the update.
    """
    logger.info("Setting rate limits for app '%s': rpm=%d, rph=%d", app_id, api_rpm, api_rph)
    return client.post(f"apps/{app_id}/rate-limit", body={
        "api_rpm": api_rpm,
        "api_rph": api_rph,
    })


def regenerate_access_token(client: DifyClient, *, app_id: str) -> dict[str, Any]:
    """Regenerate the site access token.

    Args:
        client: Authenticated Dify API client.
        app_id: Target application ID.

    Returns:
        Response with the new access token.
    """
    logger.info("Regenerating access token for app '%s'", app_id)
    return client.post(f"apps/{app_id}/site/access-token")


def _fetch_app(client: DifyClient, app_id: str) -> App:
    """Fetch current app details as fallback."""
    data = client.get(f"apps/{app_id}")
    return App(**data)
