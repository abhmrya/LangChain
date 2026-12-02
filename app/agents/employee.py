
import json

from langchain_core.messages import (
    HumanMessage,
    SystemMessage,
    ToolMessage,
)

from app.llm import get_llm
from app.tools.employee import (
    get_employee_by_id,
    list_employees,
)


EMPLOYEE_SYSTEM_PROMPT = """
You are an Employee Specialist Agent in an Enterprise AI system.

Your responsibilities:
1. Answer questions about employee records.
2. Use get_employee_by_id for a specific employee ID.
3. Use list_employees for all employees or department filtering.
4. Never invent employee information.
5. Only report information returned by authorized tools.
6. If an employee is not found, communicate that clearly.
7. Do not expose confidential information such as email addresses.
8. Do not answer unrelated weather or financial questions.
9. Present employee information clearly and professionally.
"""


class EmployeeAgent:

    def __init__(self):
        self.llm = get_llm()

        self.tools = [
            get_employee_by_id,
            list_employees,
        ]

        self.tools_by_name = {
            tool.name: tool
            for tool in self.tools
        }

        self.llm_with_tools = self.llm.bind_tools(
            self.tools
        )

    def invoke_with_data(self, user_query: str) -> dict:

        messages = [
            SystemMessage(content=EMPLOYEE_SYSTEM_PROMPT),
            HumanMessage(content=user_query),
        ]

        employee_records = []

        # Tool execution loop
        for _ in range(5):

            response = self.llm_with_tools.invoke(messages)

            messages.append(response)

            # Return both the final answer and structured records.
            if not response.tool_calls:
                return {
                    "answer": response.text,
                    "employees": employee_records,
                }

            # Execute only authorized employee tools.
            for tool_call in response.tool_calls:

                tool_name = tool_call["name"]

                selected_tool = self.tools_by_name.get(
                    tool_name
                )

                if selected_tool is None:
                    raise ValueError(
                        f"Unauthorized tool requested: {tool_name}"
                    )

                result = selected_tool.invoke(
                    tool_call["args"]
                )

                # Convert the tool's JSON string into Python data.
                try:
                    parsed_result = json.loads(str(result))
                except (TypeError, json.JSONDecodeError):
                    parsed_result = None

                # Collect structured employee records.
                if isinstance(parsed_result, dict):

                    if "employee_id" in parsed_result:
                        employee_records.append(parsed_result)

                    elif isinstance(
                        parsed_result.get("employees"),
                        list,
                    ):
                        employee_records.extend(
                            parsed_result["employees"]
                        )

                messages.append(
                    ToolMessage(
                        content=str(result),
                        tool_call_id=tool_call["id"],
                    )
                )

        raise RuntimeError(
            "Maximum tool execution rounds exceeded."
        )

    def invoke(self, user_query: str) -> str:
        result = self.invoke_with_data(user_query)
        return result["answer"]
