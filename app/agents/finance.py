from langchain_core.messages import (
    HumanMessage,
    SystemMessage,
    ToolMessage,
)

from app.llm import get_llm
from app.tools.finance import (
    get_financial_summary,
    get_financial_records,
    get_business_metrics,
)


FINANCE_SYSTEM_PROMPT = """
You are a Finance Specialist Agent in an Enterprise AI system.

Your responsibilities:

1. Answer questions about company financial information.
2. Use get_financial_summary for revenue, expenses, profit,
   and profit margin questions.
3. Use get_financial_records for quarterly financial records.
4. Use get_business_metrics for business metrics.
5. Never invent financial information.
6. Only report information returned by authorized tools.
7. Clearly mention the currency when reporting financial values.
8. If a requested financial period is not found, communicate that.
9. Do not answer employee-specific or weather-related questions.
10. Present financial information clearly and professionally.

Important rules:

- Never calculate financial figures using invented data.
- Never claim that sample database data represents actual
  company financial performance.
- If a tool returns an error, communicate that the information
  could not be retrieved.
"""


class FinanceAgent:

    def __init__(self):
        self.llm = get_llm()

        self.tools = [
            get_financial_summary,
            get_financial_records,
            get_business_metrics,
        ]

        self.tools_by_name = {
            selected_tool.name: selected_tool
            for selected_tool in self.tools
        }

        self.llm_with_tools = self.llm.bind_tools(
            self.tools
        )

    def invoke(self, user_query: str) -> str:

        messages = [
            SystemMessage(content=FINANCE_SYSTEM_PROMPT),
            HumanMessage(content=user_query),
        ]

        # Tool execution loop
        for _ in range(5):

            response = self.llm_with_tools.invoke(messages)

            messages.append(response)

            # Return final answer when no tool is requested.
            if not response.tool_calls:
                return response.text

            # Execute only authorized finance tools.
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

                messages.append(
                    ToolMessage(
                        content=str(result),
                        tool_call_id=tool_call["id"],
                    )
                )

        raise RuntimeError(
            "Maximum tool execution rounds exceeded."
        )
