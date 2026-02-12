"""Application domain models.

Mirrors the Dify frontend types from ``web/types/app.ts`` and ``web/models/debug.ts``
for use in the Python client.
"""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class AppMode(str, Enum):
    """Supported Dify application modes.

    See ``web/types/app.ts`` ``AppModeEnum``.
    """

    COMPLETION = "completion"
    WORKFLOW = "workflow"
    CHAT = "chat"
    ADVANCED_CHAT = "advanced-chat"
    AGENT_CHAT = "agent-chat"


class AppIconType(str, Enum):
    """Icon type for application branding."""

    EMOJI = "emoji"
    IMAGE = "image"
    LINK = "link"


class CompletionParams(BaseModel):
    """LLM generation parameters.

    See ``web/types/app.ts`` ``CompletionParams``.
    """

    max_tokens: int = 512
    temperature: float = Field(0.7, ge=0.0, le=2.0)
    top_p: float = Field(1.0, ge=0.0, le=1.0)
    presence_penalty: float = Field(0.0, ge=-2.0, le=2.0)
    frequency_penalty: float = Field(0.0, ge=-2.0, le=2.0)
    stop: list[str] | None = None


class ModelConfig(BaseModel):
    """Model selection and parameter configuration.

    Corresponds to the payload accepted by ``updateAppModelConfig``.
    """

    provider: str = "openai"
    model_id: str = "gpt-4o-mini"
    mode: str = "chat"
    completion_params: CompletionParams = Field(default_factory=CompletionParams)


class SiteConfig(BaseModel):
    """Public web application configuration.

    See ``web/types/app.ts`` ``SiteConfig``.
    """

    title: str = ""
    description: str = ""
    copyright: str = ""
    privacy_policy: str = ""
    custom_disclaimer: str = ""
    default_language: str = "en-US"


class CreateAppRequest(BaseModel):
    """Request body for creating a new application.

    See ``web/service/apps.ts`` ``createApp``.
    """

    name: str
    mode: AppMode = AppMode.CHAT
    description: str = ""
    icon_type: AppIconType = AppIconType.EMOJI
    icon: str = "🤖"
    icon_background: str = "#FFEAD5"


class App(BaseModel):
    """Application response from the Dify API.

    Partial model covering the fields used by this workflow.
    See ``web/types/app.ts`` ``App``.
    """

    id: str
    name: str
    description: str = ""
    mode: AppMode
    enable_site: bool = False
    enable_api: bool = False
    api_rpm: int = 60
    api_rph: int = 3600
    model_config: dict[str, Any] | None = Field(default=None, alias="model_config")
    app_model_config: dict[str, Any] | None = Field(default=None, alias="app_model_config")
    site: dict[str, Any] | None = None
    api_base_url: str = ""
    created_at: int = 0
    updated_at: int = 0

    model_config_pydantic: Any = None  # avoid pydantic v2 namespace clash

    class Config:
        populate_by_name = True

    def __repr__(self) -> str:
        return f"App(id={self.id!r}, name={self.name!r}, mode={self.mode.value!r})"
