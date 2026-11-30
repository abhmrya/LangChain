
from typing import TypedDict, Annotated
import operator


class AgentState(TypedDict):
    """Shared state for the Enterprise AI Super Agent."""

    user_query: str

    # Supervisor
    intent: str | None
    required_agents: list[str]
    agent_tasks: dict[str, str]

    # Parallel execution reducers
    completed_agents: Annotated[list[str], operator.add]
    agent_errors: Annotated[list[str], operator.add]

    # Employee
    employee_id: int | None
    employee_data: dict | None

    # Specialist results
    weather_data: dict | None
    finance_data: dict | None
    knowledge_data: dict | None

    # Final response and errors
    final_answer: str | None
    error: str | None
