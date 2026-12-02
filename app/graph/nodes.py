
import time

from app.tools.weather import get_current_weather

from langchain_core.messages import HumanMessage, AIMessage

from app.graph.state import AgentState

from app.agents.supervisor import SupervisorAgent
from app.agents.employee import EmployeeAgent
from app.agents.weather import WeatherAgent
from app.agents.finance import FinanceAgent
from app.agents.knowledge import KnowledgeAgent
from app.agents.github import GitHubAgent


# --------------------------------------------------
# Initialize Agents
# --------------------------------------------------

supervisor = SupervisorAgent()
employee_agent = EmployeeAgent()
weather_agent = WeatherAgent()
finance_agent = FinanceAgent()
knowledge_agent = KnowledgeAgent()
github_agent = GitHubAgent()


# --------------------------------------------------
# 1. Query Validation
# --------------------------------------------------

def validate_query_node(state: AgentState) -> dict:
    user_query = state["user_query"]

    if not user_query or not user_query.strip():
        return {"error": "The user query cannot be empty."}

    return {"error": None}


def route_after_validation(state: AgentState) -> str:
    if state["error"]:
        return "end"

    return "record_user_message"


# --------------------------------------------------
# 2. Record User Message
# --------------------------------------------------

def record_user_message_node(state: AgentState) -> dict:
    return {
        "messages": [
            HumanMessage(content=state["user_query"])
        ]
    }


# --------------------------------------------------
# 3. Supervisor
# --------------------------------------------------

def supervisor_node(state: AgentState) -> dict:
    try:
        messages = state.get("messages", [])

        previous_messages = messages[:-1]
        previous_messages = previous_messages[-10:]

        conversation_context = []

        for message in previous_messages:
            role = message.type.upper()
            content = str(message.content)

            conversation_context.append(
                f"{role}: {content}"
            )

        if conversation_context:
            contextual_query = (
                "PREVIOUS CONVERSATION:\n"
                + "\n".join(conversation_context)
                + "\n\nCURRENT USER QUESTION:\n"
                + state["user_query"]
            )
        else:
            contextual_query = state["user_query"]

        result = supervisor.classify_query(contextual_query)
        classification = result.model_dump()

        return {
            "intent": classification["intent"],
            "required_agents": classification["required_agents"],
            "agent_tasks": classification["agent_tasks"],
            "employee_id": classification["employee_id"],

            # Reset per-turn execution tracking.
            "completed_agents": None,
            "agent_errors": None,

            # Reset employee information.
            "employee_data": None,
            "city": None,
            "current_employee": None,

            # Reset weather information.
            "weather_data": None,
            "weather_results": None,

            # Reset other specialist results.
            "finance_data": None,
            "knowledge_data": None,
            "github_data": None,
            "final_answer": None,

            "error": None,
        }

    except Exception as error:
        return {
            "error": f"Supervisor classification failed: {error}"
        }


# --------------------------------------------------
# 4. Employee Specialist
# --------------------------------------------------

def employee_node(state: AgentState) -> dict:
    try:
        task = state["agent_tasks"].get(
            "employee",
            state["user_query"],
        )

        result = employee_agent.invoke_with_data(task)

        employees = result["employees"]

        city = (
            employees[0].get("city")
            if len(employees) == 1
            else None
        )

        return {
            "employee_data": {
                "answer": result["answer"],
                "employees": employees,
            },
            "employee_id": (
                employees[0].get("employee_id")
                if len(employees) == 1
                else state.get("employee_id")
            ),
            "city": city,
            "completed_agents": ["employee"],
        }

    except Exception as error:
        return {
            "agent_errors": [
                f"Employee agent failed: {error}"
            ]
        }


# --------------------------------------------------
# 5. Single Employee Weather Specialist
# --------------------------------------------------

def weather_node(state: AgentState) -> dict:
    try:
        if "employee" in state["required_agents"]:
            city = state.get("city")

            if not city:
                raise ValueError(
                    "Employee city is unavailable. "
                    "Weather lookup cannot continue."
                )

            task = f"Get the current weather in {city}."

        else:
            task = state["agent_tasks"].get(
                "weather",
                state["user_query"],
            )

        response = weather_agent.invoke(task)

        return {
            "weather_data": {
                "city": state.get("city"),
                "answer": response,
            },
            "completed_agents": ["weather"],
        }

    except Exception as error:
        return {
            "agent_errors": [
                f"Weather agent failed: {error}"
            ]
        }


# --------------------------------------------------
# 6. Parallel Weather Worker with Retry
# --------------------------------------------------

def weather_worker_node(state: AgentState) -> dict:
    """
    Retrieve weather for one employee.

    Retry temporary API failures up to three times.
    Preserve successful results from other workers.
    """

    employee = state.get("current_employee")

    if not employee:
        return {
            "agent_errors": [
                "Weather worker received no employee record."
            ]
        }

    employee_id = employee.get("employee_id")
    employee_name = employee.get("full_name")
    city = employee.get("city")

    if not city:
        return {
            "agent_errors": [
                f"Employee {employee_id} has no city."
            ]
        }

    max_attempts = 3

    retryable_errors = (
        "429",
        "500",
        "502",
        "503",
        "504",
        "timeout",
        "timed out",
        "connection",
        "temporarily unavailable",
        "temporary failure",
    )

    for attempt in range(1, max_attempts + 1):

        try:
            result = get_current_weather.invoke({
                "city": city
            })

            return {
                "weather_results": [
                    {
                        "employee_id": employee_id,
                        "employee_name": employee_name,
                        "city": city,
                        "weather": str(result),
                        "status": "success",
                        "attempts": attempt,
                    }
                ]
            }

        except Exception as error:

            error_message = str(error)

            is_retryable = any(
                keyword in error_message.lower()
                for keyword in retryable_errors
            )

            if not is_retryable:
                break

            if attempt == max_attempts:
                break

            delay = 2 ** (attempt - 1)
            time.sleep(delay)

    return {
        "agent_errors": [
            f"Weather lookup failed for employee "
            f"{employee_id} ({city}) after "
            f"{attempt} attempt(s): {error_message}"
        ]
    }


# --------------------------------------------------
# 7. Collect Parallel Weather Results
# --------------------------------------------------

def finalize_weather_workers_node(state: AgentState) -> dict:
    """
    Combine all parallel weather worker results.
    """

    weather_results = state.get("weather_results", [])

    if weather_results:
        formatted_results = []

        for result in weather_results:
            formatted_results.append(
                f"Employee: {result['employee_name']} "
                f"(ID: {result['employee_id']})\n"
                f"City: {result['city']}\n"
                f"Weather: {result['weather']}"
            )

        answer = "\n\n".join(formatted_results)

    else:
        answer = "No employee weather results were returned."

    return {
        "weather_data": {
            "answer": answer,
            "results": weather_results,
        },
        "completed_agents": ["weather"],
    }


# --------------------------------------------------
# 8. Finance Specialist
# --------------------------------------------------

def finance_node(state: AgentState) -> dict:
    try:
        task = state["agent_tasks"].get(
            "finance",
            state["user_query"],
        )

        response = finance_agent.invoke(task)

        return {
            "finance_data": {
                "answer": response
            },
            "completed_agents": ["finance"],
        }

    except Exception as error:
        return {
            "agent_errors": [
                f"Finance agent failed: {error}"
            ]
        }


# --------------------------------------------------
# 9. Knowledge Specialist
# --------------------------------------------------

def knowledge_node(state: AgentState) -> dict:
    try:
        task = state["agent_tasks"].get(
            "knowledge",
            state["user_query"],
        )

        response = knowledge_agent.answer(task)

        return {
            "knowledge_data": response,
            "completed_agents": ["knowledge"],
        }

    except Exception as error:
        return {
            "agent_errors": [
                f"Knowledge agent failed: {error}"
            ]
        }


# --------------------------------------------------
# 10. GitHub Specialist
# --------------------------------------------------

def github_node(state: AgentState) -> dict:
    try:
        task = state["agent_tasks"].get(
            "github",
            state["user_query"],
        )

        response = github_agent.invoke(task)

        return {
            "github_data": response,
            "completed_agents": ["github"],
        }

    except Exception as error:
        return {
            "agent_errors": [
                f"GitHub agent failed: {error}"
            ]
        }


# --------------------------------------------------
# 11. Aggregation
# --------------------------------------------------

def aggregate_results_node(state: AgentState) -> dict:
    results = []

    for agent in state["required_agents"]:

        if agent == "employee" and state.get("employee_data"):
            results.append(
                state["employee_data"]["answer"]
            )

        elif agent == "weather" and state.get("weather_data"):
            results.append(
                state["weather_data"]["answer"]
            )

        elif agent == "finance" and state.get("finance_data"):
            results.append(
                state["finance_data"]["answer"]
            )

        elif agent == "knowledge" and state.get("knowledge_data"):
            knowledge = state["knowledge_data"]

            if isinstance(knowledge, dict):
                results.append(
                    knowledge.get("answer", str(knowledge))
                )
            else:
                results.append(str(knowledge))

        elif agent == "github" and state.get("github_data"):
            results.append(
                state["github_data"]
            )

    if state["agent_errors"]:
        results.append(
            "Some specialist agents encountered errors:\n"
            + "\n".join(state["agent_errors"])
        )

    final_answer = (
        "\n\n".join(results)
        if results
        else "No specialist returned a result for this request."
    )

    return {
        "final_answer": final_answer,
        "error": (
            "\n".join(state["agent_errors"])
            if state["agent_errors"]
            else None
        ),
        "messages": [
            AIMessage(content=final_answer)
        ],
    }


# --------------------------------------------------
# 12. Unsupported Request
# --------------------------------------------------

def unsupported_node(state: AgentState) -> dict:
    answer = (
        "The requested agent combination is not supported."
    )

    return {
        "final_answer": answer,
        "error": None,
        "messages": [
            AIMessage(content=answer)
        ],
    }


# --------------------------------------------------
# 13. Sequential Specialist Routing
# --------------------------------------------------

def route_after_specialist(state: AgentState) -> str:
    if state["agent_errors"]:
        return "aggregate"

    completed = set(state["completed_agents"])

    for agent in state["required_agents"]:
        if agent not in completed:
            return agent

    return "aggregate"
