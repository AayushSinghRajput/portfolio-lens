from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.ai import AIChatRequest, AIChatResponse
from app.services.ai_agent.agent import AIAgentUnavailableError, run_ai_chat

router = APIRouter(prefix="/api/ai", tags=["AI Analyst"])


@router.post("/chat", response_model=AIChatResponse)
def chat_with_analyst(
    payload: AIChatRequest,
    db: Session = Depends(get_db),
) -> AIChatResponse:
    try:
        return run_ai_chat(db, payload)
    except AIAgentUnavailableError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
