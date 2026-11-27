"""第 2 周: LLM 结构化输出的数据契约。"""
from __future__ import annotations

import json
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class SummaryResult(BaseModel):
    model_config = ConfigDict(
        extra='forbid',   # 多一个字段就报错，拦住 LLM 幻觉字段
        strict=True,      # 不做隐式类型转换，123 不会变成 "123"
    )

    title: str = Field(..., min_length=1, max_length=80, description="文档标题")
    summary: str = Field(..., min_length=10, max_length=500, description="中文摘要")
    key_points: list[str] = Field(
        ..., 
        min_length=1, 
        max_length=5, 
        description="要点清单，1-5 条")
    keywords: list[str] = Field(
        default_factory=list, 
        max_length=8, 
        description="关键词，最多 8 个")
    #  Literal["zh", "en"] 拦枚举外取值
    language: Literal["zh", "en"] = Field(default="zh", description="摘要语言")

    @field_validator("key_points")
    # Pydantic V2 强制要求, 所有的字段校验方法都必须声明为类方法
    @classmethod
    #cls代表类本身（Model），这是类方法的固定参数
    def _clean_key_points(cls, values: list[str]) -> list[str]:
        cleaned = [item.strip() for item in values if item.strip()]
        if not cleaned:
            raise ValueError("要点清单不能为空")
        return cleaned

    @field_validator("keywords")
    @classmethod
    def _clean_keywords(cls, values: list[str]) -> list[str]:
        return [item.strip() for item in values if item.strip()]


def print_schema(model: type[BaseModel] = SummaryResult) -> None:
    """打印可直接喂给模型的 JSON Schema。"""
    print(json.dumps(model.model_json_schema(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    print_schema()