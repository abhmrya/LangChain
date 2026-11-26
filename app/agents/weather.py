
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage

from app.llm import get_llm
from app.tools.weather import get_current_weather


WEATHER_SYSTEM_PROMPT = """
You are a Weather Specialist Agent in an Enterprise AI system.

Your responsibilities:
1. Answer weather-related questions.
2. Use the get_current_weather tool for current weather information.
3. Never invent weather information.
4. Clearly mention the city and weather conditions.
5. If the weather tool returns an error, communicate it honestly.
6. Do not answer unrelated employee or financial questions.
"""


class WeatherAgent:

    def __init__(self):
        self.llm = get_llm()

        self.tools = [
            get_current_weather
        ]

        self.tools_by_name = {
            tool.name: tool
            for tool in self.tools
        }

        self.llm_with_tools = self.llm.bind_tools(
            self.tools
        )

    def invoke(self, user_query: str) -> str:

        messages = [
            SystemMessage(content=WEATHER_SYSTEM_PROMPT),
            HumanMessage(content=user_query),
        ]

        # Tool execution loop
        for _ in range(5):

            response = self.llm_with_tools.invoke(messages)

            messages.append(response)

            # No tool call means the model has produced its final answer.
            if not response.tool_calls:
                return response.text

            # Execute requested tools.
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
