
from typing import Literal

from pydantic import BaseModel, Field


class QueryIntent(BaseModel):
    intent: Literal[
        "employee_query",
        "finance_query",
        "weather_query",
        "github_query",
        "knowledge_query",
        "multi_step_query",
        "general_query",
    ]

    required_agents: list[Literal[
        "employee",
        "finance",
        "weather",
        "github",
        "knowledge",
        "supervisor",
    ]]

    employee_scope: Literal[
        "single",
        "all",
        "filtered",
        "not_applicable",
    ]

    employee_id: int | None = None
    city: str | None = None

    # Individual tasks assigned to specialist agents.
    agent_tasks: dict[str, str] = Field(default_factory=dict)
