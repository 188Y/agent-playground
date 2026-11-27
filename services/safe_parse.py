"""第 2 周：LLM 输出的结构化校验与失败回灌重试。"""

from __future__ import annotations

import json
from collections.abc import Callable
from typing import TypeVar

from pydantic import BaseModel, ValidationError
from pydantic_core import ErrorDetails

T = TypeVar("T", bound=BaseModel)


class StructuredParseError(ValueError):
    """重试耗尽后仍无法得到合法 JSON。"""

    def __init__(
        self,
        message: str,
        *,
        raw_text: str,
        errors: list[ErrorDetails],
    ) -> None:
        super().__init__(message)
        self.raw_text = raw_text
        self.errors = errors


def _validate(
    model: type[T], raw_text: str
) -> tuple[T | None, ValidationError | None]:
    try:
        return model.model_validate_json(raw_text), None
    except ValidationError as exc:
        return None, exc


def _repair_prompt(
    model: type[BaseModel],
    raw_text: str,
    errors: list[ErrorDetails],
) -> str:
    schema = json.dumps(model.model_json_schema(), ensure_ascii=False, indent=2)
    error_text = json.dumps(errors, ensure_ascii=False, indent=2, default=str)
    # ValidationError 告诉模型哪里出错
    return (
        "你上一次输出的 JSON 不符合 schema。请只输出修正后的 JSON，不要解释。\n"
        f"Schema:\n{schema}\n"
        f"ValidationError:\n{error_text}\n"
        f"原输出:\n{raw_text}"
    )


def safe_parse(
    model: type[T],
    raw_text: str,
    retry: int = 1,
    *,
    call_model: Callable[[str], str] | None = None,
) -> T:
    """校验 raw_text；失败时把错误回灌给 call_model 再试一次。

    第 2 周还没有 LLM 客户端，call_model 用假函数注入；
    第 3 周把 llm_client.chat 传进来即可，函数体不用改。
    """
    parsed, error = _validate(model, raw_text)
    if parsed is not None:
        return parsed
    assert error is not None
    errors = error.errors()

    for _ in range(max(0, retry)):
        if call_model is None:
            raise StructuredParseError(
                "JSON 校验失败，且未提供 call_model，无法重试",
                raw_text=raw_text,
                errors=errors,
            ) from error
        # 回灌 把校验失败的信息重新塞回给模型 重新生成一次
        repaired = call_model(_repair_prompt(model, raw_text, errors))
        parsed, error = _validate(model, repaired)
        if parsed is not None:
            return parsed
        assert error is not None
        errors = error.errors()

    raise StructuredParseError(
        f"JSON 校验失败，已重试 {max(0, retry)} 次",
        raw_text=raw_text,
        errors=errors,
    ) from error
