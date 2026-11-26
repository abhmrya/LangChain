
from app.llm import get_llm
from app.prompts import (
    SUPERVISOR_PROMPT,
    INTENT_CLASSIFICATION_PROMPT,
)
from app.schemas.intent import QueryIntent


class SupervisorAgent:

    def __init__(self):
        self.llm = get_llm()

        # Natural language response chain
        self.chain = (
            SUPERVISOR_PROMPT
            | self.llm
        )

        # Structured intent classification chain
        self.classifier = (
            INTENT_CLASSIFICATION_PROMPT
            | self.llm.with_structured_output(QueryIntent)
        )

    def invoke(self, user_query: str) -> str:
        response = self.chain.invoke(
            {"user_query": user_query}
        )

        return response.text

    def classify_query(self, user_query: str) -> QueryIntent:
        result = self.classifier.invoke(
            {"user_query": user_query}
        )

        return result
