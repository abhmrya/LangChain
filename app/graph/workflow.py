
from langgraph.graph import StateGraph, START, END

from app.graph.state import AgentState

from app.graph.nodes import (
    validate_query_node,
    route_after_validation,
    supervisor_node,
    route_after_supervisor,
    employee_node,
    weather_node,
    finance_node,
    knowledge_node,
    route_after_specialist,
    aggregate_results_node,
    unsupported_node,
)


def create_employee_graph():
    builder = StateGraph(AgentState)

    # Register nodes
    builder.add_node("validate", validate_query_node)
    builder.add_node("supervisor", supervisor_node)

    builder.add_node("employee", employee_node)
    builder.add_node("weather", weather_node)
    builder.add_node("finance", finance_node)
    builder.add_node("knowledge", knowledge_node)

    builder.add_node("aggregate", aggregate_results_node)
    builder.add_node("unsupported", unsupported_node)

    # Start
    builder.add_edge(START, "validate")

    # Validation routing
    builder.add_conditional_edges(
        "validate",
        route_after_validation,
        {
            "supervisor": "supervisor",
            "end": END,
        },
    )

    # Supervisor routing
    builder.add_conditional_edges(
        "supervisor",
        route_after_supervisor,
        {
            "employee": "employee",
            "weather": "weather",
            "finance": "finance",
            "knowledge": "knowledge",
            "unsupported": "unsupported",
            "end": END,
        },
    )

    # Specialist routing
    specialist_routes = {
        "employee": "employee",
        "weather": "weather",
        "finance": "finance",
        "knowledge": "knowledge",
        "aggregate": "aggregate",
        "end": END,
    }

    builder.add_conditional_edges(
        "employee",
        route_after_specialist,
        specialist_routes,
    )

    builder.add_conditional_edges(
        "weather",
        route_after_specialist,
        specialist_routes,
    )

    builder.add_conditional_edges(
        "finance",
        route_after_specialist,
        specialist_routes,
    )

    builder.add_conditional_edges(
        "knowledge",
        route_after_specialist,
        specialist_routes,
    )

    # Final nodes
    builder.add_edge("aggregate", END)
    builder.add_edge("unsupported", END)

    return builder.compile()
