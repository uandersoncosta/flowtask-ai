"""
AI Chat Endpoint
================
You should implement here:

- POST /v1/chat: receives the user's message, runs the PydanticAI agent
  (app/agent/agent.py) and returns its response.

The endpoint must:
1. Require authentication (`Depends(get_current_user)`)
2. Build the agent dependencies (db session + current user id) and call
   `await agent.run(message, deps=...)`
3. Return a `ChatResponse` (app/schemas/chat.py)
4. Handle LLM failures gracefully: if the model/provider fails, return a
   clear error (e.g. 502/503) instead of an unhandled 500 with a stack trace.

Example request body:
    {
        "message": "Cadastre uma tarefa urgente chamada 'Revisar relatório
                    financeiro' para o departamento Comercial"
    }

Expected result: a new task (priority=urgent, department=Comercial) exists in
the database for the CURRENT user, and the response explains what was done.
"""

import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic_ai.messages import ModelMessagesTypeAdapter
from sqlalchemy.ext.asyncio import AsyncSession

from app.agent.agent import AgentDeps, agent
from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.chat import ChatRequest, ChatResponse
from app.schemas.task import TaskResponse

logger = logging.getLogger(__name__)

router = APIRouter()

DbSession = Annotated[AsyncSession, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]


@router.post("", response_model=ChatResponse)
async def chat(
    chat_request: ChatRequest,
    db: DbSession,
    current_user: CurrentUser,
) -> ChatResponse:
    """Process a natural language message using the AI task agent."""

    deps = AgentDeps(
        db=db,
        user_id=current_user.id,
    )

    try:
        message_history = ModelMessagesTypeAdapter.validate_python(
            chat_request.message_history
        )

        result = await agent.run(
            chat_request.message,
            deps=deps,
            message_history=message_history,
        )

        created_task = (
            TaskResponse.model_validate(deps.created_task)
            if deps.created_task is not None
            else None
        )

        updated_history = ModelMessagesTypeAdapter.dump_python(
            result.all_messages(),
            mode="json",
        )

        return ChatResponse(
            reply=str(result.output),
            created_task=created_task,
            message_history=updated_history,
        )

    except Exception as exc:
        logger.exception(
            "AI chat execution failed",
            extra={"user_id": str(current_user.id)},
        )

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The AI assistant is temporarily unavailable.",
        ) from exc
