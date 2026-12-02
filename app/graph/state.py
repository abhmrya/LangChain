
from typing import TypedDict, Annotated

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages


def merge_turn_list(
    current: list[str] | None,
    update: list[str] | None,
) -> list[str]:
    """Append new values or reset the list for a new conversation turn."""

    if update is None:
        return []

    return (current or []) + update


def merge_weather_results(
    current: list[dict] | None,
    update: list[dict] | None,
) -> list[dict]:
    """Collect weather results from parallel workers or reset per turn."""

    if update is None:
        return []

    return (current or []) + update


class AgentState(TypedDict):
    """Shared state for the Enterprise AI Super Agent."""

    # User input
    user_query: str

    # Conversation memory
    messages: Annotated[list[AnyMessage], add_messages]

    # Supervisor
    intent: str | None
    required_agents: list[str]
    agent_tasks: dict[str, str]

    # Per-turn execution tracking
    completed_agents: Annotated[list[str], merge_turn_list]
    agent_errors: Annotated[list[str], merge_turn_list]

    # Employee
    employee_id: int | None
    employee_data: dict | None
    city: str | None

    # Parallel weather worker input
    current_employee: dict | None

    # Weather results collected from parallel workers
    weather_results: Annotated[
        list[dict],
        merge_weather_results,
    ]

    # Specialist results
    weather_data: dict | None
    finance_data: dict | None
    knowledge_data: dict | None
    github_data: str | None

    # Final response and errors
    final_answer: str | None
    error: str | None
