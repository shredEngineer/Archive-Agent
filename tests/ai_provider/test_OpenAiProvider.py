#  Copyright © 2025 Dr.-Ing. Paul Wilhelm <paul@wilhelm.dev>
#  This file is part of Archive Agent. See LICENSE for details.

import pytest

from archive_agent.ai_provider.OpenAiProvider import _reasoning_model_kwargs


def _base() -> dict:
    return {"temperature": 0, "input": [], "text": {"format": {"type": "json_schema"}}}


@pytest.mark.parametrize("model", ["gpt-5-2025-08-07", "gpt-5", "gpt-5-mini-2025-08-07", "gpt-5-nano"])
def test_original_gpt_5_family_keeps_minimal(model: str) -> None:
    kwargs = _reasoning_model_kwargs(model, "chunk", _base())
    assert kwargs["reasoning"] == {"effort": "minimal"}
    assert "temperature" not in kwargs
    assert kwargs["text"]["verbosity"] == "low"


@pytest.mark.parametrize("model", ["gpt-6.2-sol", "gpt-6.1-terra", "gpt-6-luna", "gpt-5.1-2025-11-13"])
@pytest.mark.parametrize("op", ["chunk", "rerank", "vision"])
def test_later_models_map_minimal_to_low(model: str, op: str) -> None:
    kwargs = _reasoning_model_kwargs(model, op, _base())
    assert kwargs["reasoning"] == {"effort": "low"}
    assert "temperature" not in kwargs


def test_query_effort_unchanged() -> None:
    kwargs = _reasoning_model_kwargs("gpt-6.2-sol", "query", _base())
    assert kwargs["reasoning"] == {"effort": "low"}
    assert kwargs["text"]["verbosity"] == "high"


def test_non_reasoning_model_passes_through() -> None:
    base = _base()
    kwargs = _reasoning_model_kwargs("gpt-4.1-2025-04-14", "chunk", base)
    assert kwargs == base
    assert kwargs["temperature"] == 0


def test_defaults_are_not_mutated() -> None:
    _reasoning_model_kwargs("gpt-6.2-sol", "chunk", _base())
    assert _reasoning_model_kwargs("gpt-5", "chunk", _base())["reasoning"] == {"effort": "minimal"}
