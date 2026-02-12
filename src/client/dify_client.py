"""Low-level HTTP client for the Dify Console API.

Handles authentication, request/response serialization, and SSE streaming.
All endpoint-specific logic lives in the steps/ package.
"""

from __future__ import annotations

import json
import logging
from typing import Any, Callable, Iterator

import requests
import sseclient

logger = logging.getLogger(__name__)


class DifyClientError(Exception):
    """Raised when a Dify API request fails."""

    def __init__(self, status_code: int, message: str, response_body: Any = None) -> None:
        self.status_code = status_code
        self.response_body = response_body
        super().__init__(f"HTTP {status_code}: {message}")


class DifyClient:
    """Authenticated HTTP client for the Dify Console API.

    Args:
        base_url: Root URL of the Dify console API (e.g. ``http://localhost/console/api``).
        api_key: Bearer token for authentication.
        timeout: Request timeout in seconds.

    Example::

        client = DifyClient("http://localhost/console/api", api_key="sk-...")
        apps = client.get("apps", params={"page": 1, "limit": 10})
    """

    def __init__(self, base_url: str, api_key: str, timeout: int = 30) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._session = requests.Session()
        self._session.headers.update({
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        })

    def _url(self, path: str) -> str:
        path = path.lstrip("/")
        return f"{self.base_url}/{path}"

    def _handle_response(self, resp: requests.Response) -> Any:
        if not resp.ok:
            try:
                body = resp.json()
            except ValueError:
                body = resp.text
            raise DifyClientError(resp.status_code, resp.reason, body)
        if resp.status_code == 204:
            return None
        return resp.json()

    def get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        """Send a GET request.

        Args:
            path: API path relative to base_url.
            params: Query parameters.

        Returns:
            Parsed JSON response.
        """
        logger.debug("GET %s params=%s", path, params)
        resp = self._session.get(self._url(path), params=params, timeout=self.timeout)
        return self._handle_response(resp)

    def post(self, path: str, body: dict[str, Any] | None = None) -> Any:
        """Send a POST request.

        Args:
            path: API path relative to base_url.
            body: JSON request body.

        Returns:
            Parsed JSON response.
        """
        logger.debug("POST %s", path)
        resp = self._session.post(self._url(path), json=body or {}, timeout=self.timeout)
        return self._handle_response(resp)

    def put(self, path: str, body: dict[str, Any] | None = None) -> Any:
        """Send a PUT request."""
        logger.debug("PUT %s", path)
        resp = self._session.put(self._url(path), json=body or {}, timeout=self.timeout)
        return self._handle_response(resp)

    def patch(self, path: str, body: dict[str, Any] | None = None) -> Any:
        """Send a PATCH request."""
        logger.debug("PATCH %s", path)
        resp = self._session.patch(self._url(path), json=body or {}, timeout=self.timeout)
        return self._handle_response(resp)

    def delete(self, path: str, params: dict[str, Any] | None = None) -> Any:
        """Send a DELETE request."""
        logger.debug("DELETE %s", path)
        resp = self._session.delete(self._url(path), params=params, timeout=self.timeout)
        return self._handle_response(resp)

    def sse_post(
        self,
        path: str,
        body: dict[str, Any],
        *,
        on_data: Callable[[str], None] | None = None,
        on_error: Callable[[str], None] | None = None,
    ) -> Iterator[dict[str, Any]]:
        """Send a streaming POST request and yield SSE events.

        The Dify debug/completion endpoints return Server-Sent Events.
        This method streams them incrementally.

        Args:
            path: API path.
            body: JSON request body (``response_mode: streaming`` is added automatically).
            on_data: Optional callback invoked for each data chunk.
            on_error: Optional callback invoked on stream errors.

        Yields:
            Parsed JSON event data dictionaries.
        """
        body = {**body, "response_mode": "streaming"}
        logger.debug("SSE POST %s", path)
        resp = self._session.post(
            self._url(path),
            json=body,
            stream=True,
            timeout=self.timeout,
        )
        if not resp.ok:
            try:
                error_body = resp.json()
            except ValueError:
                error_body = resp.text
            raise DifyClientError(resp.status_code, resp.reason, error_body)

        client = sseclient.SSEClient(resp)
        for event in client.events():
            if not event.data:
                continue
            try:
                data = json.loads(event.data)
            except json.JSONDecodeError:
                if on_error:
                    on_error(event.data)
                continue

            if on_data:
                on_data(event.data)
            yield data

    def __repr__(self) -> str:
        return f"DifyClient(base_url={self.base_url!r})"
