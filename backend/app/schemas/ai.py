from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class ChatMessageInput(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(..., min_length=1, max_length=4000)


class AIChatRequest(BaseModel):
    portfolio_id: int | None = None
    messages: list[ChatMessageInput] = Field(..., min_length=1, max_length=20)


class ToolExecutionTrace(BaseModel):
    tool_name: str
    arguments: dict[str, Any]
    status: Literal["success", "error"]
    summary: str


class AIChatResponse(BaseModel):
    reply: str
    model: str
    iterations_used: int
    tools_invoked: list[ToolExecutionTrace]
    disclaimer: str
