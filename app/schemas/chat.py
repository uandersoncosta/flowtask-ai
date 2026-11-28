"""
Chat Schemas
============
Pydantic v2 models for the AI chat endpoint.

You should implement here:
- ChatRequest: message (str, not empty, reasonable max length)
- ChatResponse: reply (str) - the agent's text answer,
  created_task (TaskResponse | None) - the task created by the agent, if any

The frontend uses `created_task` to refresh the task list after a chat message.
"""

from pydantic import BaseModel, Field

from app.schemas.task import TaskResponse


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)


class ChatResponse(BaseModel):
    reply: str
    created_task: TaskResponse | None = None
