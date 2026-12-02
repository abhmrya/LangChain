
from app.graph.workflow import create_employee_graph


def test_graph_creation():
    """
    Verify that the employee AI graph initializes
    and contains its essential workflow nodes.
    """

    graph = create_employee_graph()

    assert graph is not None

    required_nodes = {
        "supervisor",
        "employee_parallel",
        "finance_parallel",
        "weather_worker",
        "finalize_weather_workers",
        "aggregate",
        "unsupported",
    }

    actual_nodes = set(graph.nodes.keys())

    missing_nodes = required_nodes - actual_nodes

    assert not missing_nodes, (
        f"Missing workflow nodes: {missing_nodes}"
    )
