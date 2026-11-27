"""第 2 周: safe_parse 的 5 个 pytest 用例。"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from core.schemas import SummaryResult
from services.safe_parse import StructuredParseError, safe_parse

FIXTURES = Path(__file__).parent / "fixtures" / "bad_json_cases.json"
CASES: dict[str, str] = json.loads(FIXTURES.read_text(encoding="utf-8"))

VALID = json.dumps(
    {
        "title": "RAG 入门",
        "summary": "这是一段足够长的中文摘要，用来通过最小长度校验。",
        "key_points": ["切分文档", "检索 top4", "拼接 prompt"],
        "keywords": ["RAG", "Chroma"],
    },
    ensure_ascii=False,
)


def test_valid_json_returns_model_without_retry() -> None:
    calls: list[str] = []

    def fake(prompt: str) -> str:
        calls.append(prompt)
        return VALID

    result = safe_parse(SummaryResult, VALID, retry=1, call_model=fake)
    assert result.title == "RAG 入门"
    assert calls == []


def test_missing_field_is_repaired_once() -> None:
    seen: list[str] = []

    def fake(prompt: str) -> str:
        seen.append(prompt)
        return VALID

    result = safe_parse(
        SummaryResult, CASES["missing_field"], retry=1, call_model=fake
    )
    assert result.title == "RAG 入门"
    assert len(seen) == 1
    assert "title" in seen[0]


def test_strict_type_error_retries_and_fails() -> None:
    calls: list[str] = []

    def fake(prompt: str) -> str:
        calls.append(prompt)
        return CASES["wrong_type"]

    with pytest.raises(StructuredParseError) as exc_info:
        safe_parse(SummaryResult, CASES["wrong_type"], retry=1, call_model=fake)

    assert len(calls) == 1
    assert "已重试 1 次" in str(exc_info.value)
    assert any(e["loc"] == ("title",) for e in exc_info.value.errors)


def test_extra_field_is_forbidden() -> None:
    def fake(prompt: str) -> str:
        return CASES["extra_field"]

    with pytest.raises(StructuredParseError) as exc_info:
        safe_parse(SummaryResult, CASES["extra_field"], retry=1, call_model=fake)

    assert any(e.get("type") == "extra_forbidden" for e in exc_info.value.errors)


def test_empty_text_is_repaired_once() -> None:
    calls: list[str] = []
    def fake(prompt: str) -> str:
        calls.append(prompt)
        assert "json_invalid" in prompt
        return VALID

    result = safe_parse(SummaryResult, "", retry=1, call_model=fake)
    
    assert result.title == "RAG 入门"
    assert len(calls) == 1
