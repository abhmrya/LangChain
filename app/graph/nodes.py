
from app.graph.state import AgentState

from app.agents.supervisor import SupervisorAgent
from app.agents.employee import EmployeeAgent
from app.agents.weather import WeatherAgent
from app.agents.finance import FinanceAgent
from app.agents.knowledge import KnowledgeAgent


# Initialize agents
supervisor = SupervisorAgent()
employee_agent = EmployeeAgent()
weather_agent = WeatherAgent()
finance_agent = FinanceAgent()
knowledge_agent = KnowledgeAgent()


def validate_query_node(state: AgentState) -> dict:
    user_query = state["user_query"]

    if not user_query or not user_query.strip():
        return {"error": "The user query cannot be empty."}

    return {"error": None}


def route_after_validation(state: AgentState) -> str:
    if state["error"]:
        return "end"

    return "supervisor"


def supervisor_node(state: AgentState) -> dict:
    try:
        result = supervisor.classify_query(state["user_query"])
        classification = result.model_dump()

        return {
            "intent": classification["intent"],
            "required_agents": classification["required_agents"],
            "agent_tasks": classification["agent_tasks"],
            "employee_id": classification["employee_id"],
            "completed_agents": [],
            "error": None,
        }

    except Exception as error:
        return {"error": f"Supervisor classification failed: {error}"}


def route_after_supervisor(state: AgentState) -> str:
    if state["error"]:
        return "end"

    required_agents = state["required_agents"]

    if not required_agents:
        return "unsupported"

    return required_agents[0]


def employee_node(state: AgentState) -> dict:
    try:
        task = state["agent_tasks"].get(
            "employee", state["user_query"]
        )

        response = employee_agent.invoke(task)

        completed = state["completed_agents"] + ["employee"]

        return {
            "employee_data": {"answer": response},
            "completed_agents": completed,
            "error": None,
        }

    except Exception as error:
        return {"error": f"Employee agent failed: {error}"}


def weather_node(state: AgentState) -> dict:
    try:
        task = state["agent_tasks"].get(
            "weather", state["user_query"]
        )

        response = weather_agent.invoke(task)

        completed = state["completed_agents"] + ["weather"]

        return {
            "weather_data": {"answer": response},
            "completed_agents": completed,
            "error": None,
        }

    except Exception as error:
        return {"error": f"Weather agent failed: {error}"}


def finance_node(state: AgentState) -> dict:
    try:
        task = state["agent_tasks"].get(
            "finance", state["user_query"]
        )

        response = finance_agent.invoke(task)

        completed = state["completed_agents"] + ["finance"]

        return {
            "finance_data": {"answer": response},
            "completed_agents": completed,
            "error": None,
        }

    except Exception as error:
        return {"error": f"Finance agent failed: {error}"}


def knowledge_node(state: AgentState) -> dict:
    try:
        task = state["agent_tasks"].get(
            "knowledge", state["user_query"]
        )

        response = knowledge_agent.answer(task)

        completed = state["completed_agents"] + ["knowledge"]

        return {
            "knowledge_data": response,
            "completed_agents": completed,
            "error": None,
        }

    except Exception as error:
        return {"error": f"Knowledge agent failed: {error}"}


def route_after_specialist(state: AgentState) -> str:
    if state["error"]:
        return "end"

    for agent in state["required_agents"]:
        if agent not in state["completed_agents"]:
            return agent

    return "aggregate"


def aggregate_results_node(state: AgentState) -> dict:
    results = []

    for agent in state["completed_agents"]:
        if agent == "employee" and state["employee_data"]:
            results.append(state["employee_data"]["answer"])

        elif agent == "weather" and state["weather_data"]:
            results.append(state["weather_data"]["answer"])

        elif agent == "finance" and state["finance_data"]:
            results.append(state["finance_data"]["answer"])

        elif agent == "knowledge" and state["knowledge_data"]:
            results.append(state["knowledge_data"]["answer"])

    return {
        "final_answer": "\n\n".join(results),
        "error": None,
    }


def unsupported_node(state: AgentState) -> dict:
    return {
        "final_answer": (
            "The requested agent combination is not supported."
        ),
        "error": None,
    }
