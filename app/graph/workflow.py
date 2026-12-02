
from langgraph.graph import StateGraph, START, END
from langgraph.types import Send
from langgraph.checkpoint.memory import InMemorySaver

from app.graph.state import AgentState

from app.graph.nodes import (
    validate_query_node,
    route_after_validation,
    record_user_message_node,
    supervisor_node,
    employee_node,
    weather_node,
    weather_worker_node,
    finalize_weather_workers_node,
    finance_node,
    knowledge_node,
    github_node,
    route_after_specialist,
    aggregate_results_node,
    unsupported_node,
)


# --------------------------------------------------
# 1. Supervisor Routing
# --------------------------------------------------

def route_after_supervisor(state: AgentState):

    if state["error"]:
        return "end"

    required_agents = state["required_agents"]

    supported_agents = {
        "employee",
        "weather",
        "finance",
        "knowledge",
        "github",
    }

    if not required_agents:
        return "unsupported"

    if not set(required_agents).issubset(supported_agents):
        return "unsupported"

    # Employee + Finance can execute in parallel.
    if (
        set(required_agents) == {"employee", "finance"}
        and len(required_agents) == 2
    ):
        return [
            Send("employee_parallel", dict(state)),
            Send("finance_parallel", dict(state)),
        ]

    # Employee must execute before Weather.
    if (
        "employee" in required_agents
        and "weather" in required_agents
    ):
        return "employee"

    return required_agents[0]


# --------------------------------------------------
# 2. Route After Employee
# --------------------------------------------------

def route_after_employee(state: AgentState):
    """
    If multiple employees are returned, create one
    parallel weather worker for each employee.
    """

    if state["agent_errors"]:
        return "aggregate"

    employees = (
        state.get("employee_data") or {}
    ).get("employees", [])

    # Fan out weather requests for multiple employees.
    if (
        "weather" in state["required_agents"]
        and len(employees) > 1
    ):
        return [
            Send(
                "weather_worker",
                {
                    **state,
                    "current_employee": employee,
                },
            )
            for employee in employees
        ]

    # Single employee or another specialist:
    # continue through normal sequential routing.
    return route_after_specialist(state)


# --------------------------------------------------
# 3. Create Graph
# --------------------------------------------------

def create_employee_graph():

    builder = StateGraph(AgentState)

    # Common nodes
    builder.add_node("validate", validate_query_node)
    builder.add_node(
        "record_user_message",
        record_user_message_node,
    )
    builder.add_node("supervisor", supervisor_node)

    # Sequential specialist nodes
    builder.add_node("employee_seq", employee_node)
    builder.add_node("weather_seq", weather_node)
    builder.add_node("finance_seq", finance_node)
    builder.add_node("knowledge_seq", knowledge_node)
    builder.add_node("github_seq", github_node)

    # Parallel employee-finance nodes
    builder.add_node("employee_parallel", employee_node)
    builder.add_node("finance_parallel", finance_node)

    # Parallel weather nodes
    builder.add_node("weather_worker", weather_worker_node)
    builder.add_node(
        "finalize_weather_workers",
        finalize_weather_workers_node,
    )

    # Final nodes
    builder.add_node("aggregate", aggregate_results_node)
    builder.add_node("unsupported", unsupported_node)

    # --------------------------------------------------
    # Entry and Validation
    # --------------------------------------------------

    builder.add_edge(START, "validate")

    builder.add_conditional_edges(
        "validate",
        route_after_validation,
        {
            "record_user_message": "record_user_message",
            "end": END,
        },
    )

    builder.add_edge(
        "record_user_message",
        "supervisor",
    )

    # --------------------------------------------------
    # Supervisor Routing
    # --------------------------------------------------

    builder.add_conditional_edges(
        "supervisor",
        route_after_supervisor,
        {
            "employee": "employee_seq",
            "weather": "weather_seq",
            "finance": "finance_seq",
            "knowledge": "knowledge_seq",
            "github": "github_seq",
            "unsupported": "unsupported",
            "end": END,
        },
    )

    # --------------------------------------------------
    # Employee + Finance Parallel Execution
    # --------------------------------------------------

    builder.add_edge(
        ["employee_parallel", "finance_parallel"],
        "aggregate",
    )

    # --------------------------------------------------
    # Employee -> Parallel Weather Routing
    # --------------------------------------------------

    sequential_routes = {
        "employee": "employee_seq",
        "weather": "weather_seq",
        "finance": "finance_seq",
        "knowledge": "knowledge_seq",
        "github": "github_seq",
        "aggregate": "aggregate",
        "end": END,
    }

    builder.add_conditional_edges(
        "employee_seq",
        route_after_employee,
        sequential_routes,
    )

    # --------------------------------------------------
    # Parallel Weather Worker Collection
    # --------------------------------------------------

    builder.add_edge(
        "weather_worker",
        "finalize_weather_workers",
    )

    builder.add_conditional_edges(
        "finalize_weather_workers",
        route_after_specialist,
        sequential_routes,
    )

    # --------------------------------------------------
    # Other Sequential Specialists
    # --------------------------------------------------

    for specialist in (
        "weather_seq",
        "finance_seq",
        "knowledge_seq",
        "github_seq",
    ):
        builder.add_conditional_edges(
            specialist,
            route_after_specialist,
            sequential_routes,
        )

    # --------------------------------------------------
    # Final Edges
    # --------------------------------------------------

    builder.add_edge("aggregate", END)
    builder.add_edge("unsupported", END)

    # In-memory conversation checkpointing.
    checkpointer = InMemorySaver()

    return builder.compile(
        checkpointer=checkpointer
    )
