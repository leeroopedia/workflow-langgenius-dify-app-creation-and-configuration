"""Prompt template domain models.

Mirrors the Dify types from ``web/models/debug.ts``.
"""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field


class PromptMode(str, Enum):
    """Prompt editing mode."""

    SIMPLE = "simple"
    ADVANCED = "advanced"


class PromptVariable(BaseModel):
    """A variable placeholder within a prompt template.

    See ``web/models/debug.ts`` ``PromptVariable``.
    """

    key: str
    name: str
    type: str = "string"
    required: bool = True
    default: str = ""
    max_length: int = 2000
    options: list[str] | None = None


class PromptTemplate(BaseModel):
    """Prompt template configuration.

    See ``web/models/debug.ts`` ``PromptConfig``.
    """

    mode: PromptMode = PromptMode.SIMPLE
    template: str = ""
    variables: list[PromptVariable] = Field(default_factory=list)
    opening_statement: str = ""
    suggested_questions: list[str] = Field(default_factory=list)
