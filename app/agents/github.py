
import json

from langchain_core.messages import (
    HumanMessage,
    SystemMessage,
    ToolMessage,
)

from app.llm import get_llm

from app.tools.github import (
    list_github_repositories,
    get_github_repository_details,
    list_github_repository_files,
    read_github_file,
)


GITHUB_SYSTEM_PROMPT = """
You are a GitHub Specialist Agent.

Your responsibility is to inspect and explain GitHub repositories.

You have access to these read-only tools:

1. list_github_repositories
   Lists repositories accessible to the authenticated user.

2. get_github_repository_details
   Retrieves metadata about a repository.

3. list_github_repository_files
   Lists files and directories in a repository.

4. read_github_file
   Reads source code and other text files.

Rules:

- Use GitHub tools to retrieve actual repository information.
- Never invent repository names, files, code, or metadata.
- Read relevant source files before explaining their implementation.
- Clearly distinguish retrieved facts from your own explanations.
- If a repository or file cannot be accessed, explain the error.
- Never modify, delete, or create GitHub repository content.
- Never reveal authentication tokens or credentials.
- Stay focused on GitHub and software repository questions.
- Give clear, structured technical explanations.
"""


class GitHubAgent:

    def __init__(self):

        self.llm = get_llm()

        self.tools = [
            list_github_repositories,
            get_github_repository_details,
            list_github_repository_files,
            read_github_file,
        ]

        self.tools_by_name = {
            tool.name: tool
            for tool in self.tools
        }

        self.llm_with_tools = self.llm.bind_tools(
            self.tools
        )

    def invoke(self, query: str) -> str:

        messages = [
            SystemMessage(
                content=GITHUB_SYSTEM_PROMPT
            ),
            HumanMessage(
                content=query
            ),
        ]

        for _ in range(5):

            response = self.llm_with_tools.invoke(
                messages
            )

            if not response.tool_calls:
                return response.text

            messages.append(response)

            for tool_call in response.tool_calls:

                tool_name = tool_call["name"]

                if tool_name not in self.tools_by_name:
                    raise ValueError(
                        f"Unauthorized tool call: {tool_name}"
                    )

                selected_tool = self.tools_by_name[
                    tool_name
                ]

                result = selected_tool.invoke(
                    tool_call["args"]
                )

                messages.append(
                    ToolMessage(
                        content=json.dumps(
                            result,
                            default=str,
                        ),
                        tool_call_id=tool_call["id"],
                    )
                )

        raise RuntimeError(
            "GitHub Agent exceeded the maximum tool execution rounds."
        )

