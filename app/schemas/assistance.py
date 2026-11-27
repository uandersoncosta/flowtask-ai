"""
Task Assistance Schemas
========================
Structured output of the task assistant agent (app/agent/task_assistant.py)
and response model of `POST /v1/tasks/{task_id}/assist`.

You should implement here:
- TaskAssistance:
    summary (str)                  -> what the task is about, in 1-2 sentences
    complexity (low/medium/high)
    estimated_hours (float, > 0)   -> rough effort estimate
    suggested_priority (TaskPriority) + priority_reason (str)
                                   -> does the current priority make sense?
    steps (list[str], 1 to 7 items) -> concrete action plan, in order
    risks (list[str])              -> what could go wrong / attention points
    clarifying_questions (list[str]) -> what is missing to do the task well

Use `Field(...)` with constraints and `description=` on each field:
PydanticAI sends the schema (including descriptions) to the LLM, so good
descriptions improve the output, and the constraints reject bad output.

Example:
    class TaskAssistance(BaseModel):
        summary: str = Field(description="One or two sentences about the task")
        steps: list[str] = Field(min_length=1, max_length=7,
                                 description="Concrete, ordered steps")
        ...
"""

from typing import Literal

from pydantic import BaseModel, Field

from app.models.task import TaskPriority


class TaskAssistance(BaseModel):
    summary: str = Field(
        min_length=1,
        description=(
            "A concise summary explaining what the task is about, "
            "in one or two sentences."
        )
    )

    complexity: Literal["low", "medium", "high"] = Field(
        description=(
            "Estimated complexity of the task: low, medium, or high."
        )
    )

    estimated_hours: float = Field(
        gt=0,
        description=(
            "Estimated number of hours required to complete the task. "
            "Must be greater than zero."
        )
    )

    suggested_priority: TaskPriority = Field(
        description=(
            "Recommended priority for the task: low, medium, high, "
            "or urgent."
        )
    )

    priority_reason: str = Field(
        min_length=1,
        description=(
            "Explanation of why the suggested priority is appropriate "
            "considering the task and its context."
        )
    )

    steps: list[str] = Field(
        min_length=1,
        max_length=7,
        description=(
            "Between one and seven concrete steps, ordered logically, "
            "to help the user complete the task."
        )
    )

    risks: list[str] = Field(
        default_factory=list,
        description=(
            "Potential problems, obstacles, or points requiring "
            "attention during task execution."
        )
    )

    clarifying_questions: list[str] = Field(
        default_factory=list,
        description=(
            "Questions about missing information needed to execute "
            "the task properly. If the description is insufficient, "
            "include questions instead of inventing details."
        )
    )
