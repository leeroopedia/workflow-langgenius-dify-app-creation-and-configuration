"""Knowledge base (dataset) domain models.

Mirrors the Dify types from ``web/models/datasets.ts`` and ``web/types/app.ts``.
"""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class RetrieveMethod(str, Enum):
    """Retrieval search methods for knowledge bases."""

    SEMANTIC = "semantic_search"
    FULL_TEXT = "full_text_search"
    HYBRID = "hybrid_search"
    KEYWORD = "keyword_search"


class RetrievalConfig(BaseModel):
    """Configuration for knowledge base retrieval.

    See ``web/types/app.ts`` ``RetrievalConfig``.
    """

    search_method: RetrieveMethod = RetrieveMethod.HYBRID
    top_k: int = Field(4, ge=1, le=20)
    score_threshold_enabled: bool = True
    score_threshold: float = Field(0.5, ge=0.0, le=1.0)
    reranking_enable: bool = False
    reranking_model: dict[str, str] = Field(default_factory=lambda: {
        "reranking_provider_name": "",
        "reranking_model_name": "",
    })


class DataSet(BaseModel):
    """Knowledge base response model.

    Partial model covering fields used by this workflow.
    See ``web/models/datasets.ts`` ``DataSet``.
    """

    id: str
    name: str
    description: str = ""
    permission: str = "only_me"
    indexing_technique: str = ""
    doc_form: str = ""
    word_count: int = 0
    document_count: int = 0
    app_count: int = 0
    embedding_model: str = ""
    embedding_model_provider: str = ""
    retrieval_model: dict[str, Any] | None = None
    created_at: int = 0

    def __repr__(self) -> str:
        return f"DataSet(id={self.id!r}, name={self.name!r}, docs={self.document_count})"
