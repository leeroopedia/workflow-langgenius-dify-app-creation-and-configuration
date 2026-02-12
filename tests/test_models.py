"""Unit tests for Pydantic models."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.models.app import App, AppMode, CompletionParams, CreateAppRequest, ModelConfig
from src.models.dataset import DataSet, RetrievalConfig, RetrieveMethod
from src.models.prompt import PromptMode, PromptTemplate, PromptVariable


class TestAppModels:
    def test_app_mode_values(self) -> None:
        assert AppMode.CHAT.value == "chat"
        assert AppMode.COMPLETION.value == "completion"
        assert AppMode.AGENT_CHAT.value == "agent-chat"
        assert AppMode.ADVANCED_CHAT.value == "advanced-chat"
        assert AppMode.WORKFLOW.value == "workflow"

    def test_create_app_request_defaults(self) -> None:
        req = CreateAppRequest(name="Test App")
        assert req.name == "Test App"
        assert req.mode == AppMode.CHAT
        assert req.icon == "🤖"
        assert req.description == ""

    def test_completion_params_defaults(self) -> None:
        params = CompletionParams()
        assert params.max_tokens == 512
        assert params.temperature == 0.7
        assert params.top_p == 1.0
        assert params.presence_penalty == 0.0
        assert params.frequency_penalty == 0.0

    def test_completion_params_custom(self) -> None:
        params = CompletionParams(
            max_tokens=1024,
            temperature=0.3,
            top_p=0.9,
        )
        assert params.max_tokens == 1024
        assert params.temperature == 0.3

    def test_model_config_defaults(self) -> None:
        cfg = ModelConfig()
        assert cfg.provider == "openai"
        assert cfg.model_id == "gpt-4o-mini"
        assert cfg.mode == "chat"

    def test_app_from_dict(self) -> None:
        data = {
            "id": "app-123",
            "name": "Test",
            "mode": "chat",
            "enable_site": True,
            "enable_api": False,
        }
        app = App(**data)
        assert app.id == "app-123"
        assert app.mode == AppMode.CHAT
        assert app.enable_site is True


class TestDatasetModels:
    def test_retrieve_method_values(self) -> None:
        assert RetrieveMethod.SEMANTIC.value == "semantic_search"
        assert RetrieveMethod.HYBRID.value == "hybrid_search"
        assert RetrieveMethod.FULL_TEXT.value == "full_text_search"

    def test_retrieval_config_defaults(self) -> None:
        cfg = RetrievalConfig()
        assert cfg.search_method == RetrieveMethod.HYBRID
        assert cfg.top_k == 4
        assert cfg.score_threshold == 0.5
        assert cfg.reranking_enable is False

    def test_dataset_from_dict(self) -> None:
        data = {
            "id": "ds-001",
            "name": "Test Dataset",
            "document_count": 5,
            "word_count": 10000,
        }
        ds = DataSet(**data)
        assert ds.id == "ds-001"
        assert ds.document_count == 5


class TestPromptModels:
    def test_prompt_variable(self) -> None:
        var = PromptVariable(key="query", name="User Question")
        assert var.key == "query"
        assert var.required is True
        assert var.type == "string"

    def test_prompt_template_defaults(self) -> None:
        tpl = PromptTemplate()
        assert tpl.mode == PromptMode.SIMPLE
        assert tpl.template == ""
        assert tpl.variables == []

    def test_prompt_template_custom(self) -> None:
        tpl = PromptTemplate(
            template="Answer: {{query}}",
            variables=[PromptVariable(key="query", name="Q")],
            opening_statement="Hi!",
            suggested_questions=["Q1", "Q2"],
        )
        assert len(tpl.variables) == 1
        assert tpl.opening_statement == "Hi!"
        assert len(tpl.suggested_questions) == 2
