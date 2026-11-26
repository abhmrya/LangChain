
from langchain_google_genai import ChatGoogleGenerativeAI

from app.config import LLM_MODEL


def get_llm():
    """
    Create and return the configured Gemini chat model.
    """
    llm = ChatGoogleGenerativeAI(
        model=LLM_MODEL
    )

    return llm
