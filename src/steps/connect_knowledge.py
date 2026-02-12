"""Step 4: Connect Knowledge Bases.

Attach datasets to an application and configure retrieval parameters for RAG.
Wraps ``GET /datasets``, ``GET /datasets/{id}``, and model config update
from ``web/service/datasets.ts``.
"""

from __future__ import annotations

import logging
from typing import Any

from src.client.dify_client import DifyClient
from src.models.dataset import DataSet, RetrievalConfig, RetrieveMethod

logger = logging.getLogger(__name__)


def list_datasets(
    client: DifyClient,
    *,
    page: int = 1,
    limit: int = 20,
) -> list[DataSet]:
    """List available knowledge bases (datasets).

    Args:
        client: Authenticated Dify API client.
        page: Page number (1-indexed).
        limit: Results per page.

    Returns:
        List of DataSet objects.
    """
    logger.info("Listing datasets (page=%d, limit=%d)", page, limit)
    data = client.get("datasets", params={"page": page, "limit": limit})
    datasets = [DataSet(**ds) for ds in data.get("data", [])]
    logger.info("Found %d datasets", len(datasets))
    return datasets


def get_dataset(client: DifyClient, dataset_id: str) -> DataSet:
    """Fetch details for a single dataset.

    Args:
        client: Authenticated Dify API client.
        dataset_id: Dataset ID.

    Returns:
        DataSet object.
    """
    logger.info("Fetching dataset '%s'", dataset_id)
    data = client.get(f"datasets/{dataset_id}")
    return DataSet(**data)


def connect_knowledge_bases(
    client: DifyClient,
    *,
    app_id: str,
    dataset_ids: list[str],
    retrieval_config: RetrievalConfig | None = None,
) -> dict[str, Any]:
    """Connect knowledge bases to an application for RAG.

    Args:
        client: Authenticated Dify API client.
        app_id: Target application ID.
        dataset_ids: List of dataset IDs to attach.
        retrieval_config: Retrieval configuration (search method, top_k, etc.).

    Returns:
        API response confirming the update.

    Example::

        connect_knowledge_bases(
            client,
            app_id="abc-123",
            dataset_ids=["ds-001", "ds-002"],
            retrieval_config=RetrievalConfig(
                search_method=RetrieveMethod.HYBRID,
                top_k=5,
                score_threshold=0.6,
            ),
        )
    """
    if retrieval_config is None:
        retrieval_config = RetrievalConfig()

    body: dict[str, Any] = {
        "dataset_configs": {
            "retrieval_model": "multiple",
            "datasets": {
                "datasets": [
                    {"enabled": True, "id": ds_id}
                    for ds_id in dataset_ids
                ],
            },
            "top_k": retrieval_config.top_k,
            "score_threshold_enabled": retrieval_config.score_threshold_enabled,
            "score_threshold": retrieval_config.score_threshold,
            "reranking_enable": retrieval_config.reranking_enable,
            "reranking_model": retrieval_config.reranking_model,
        },
    }

    logger.info(
        "Connecting %d knowledge bases to app '%s' (method=%s, top_k=%d)",
        len(dataset_ids), app_id,
        retrieval_config.search_method.value, retrieval_config.top_k,
    )
    result = client.post(f"apps/{app_id}/model-config", body=body)
    logger.info("Knowledge bases connected")
    return result
