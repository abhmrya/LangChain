
import os

from dotenv import load_dotenv


# Load environment variables from .env
load_dotenv()


# LLM Configuration
LLM_MODEL = os.getenv(
    "LLM_MODEL",
    "gemini-3.5-flash-lite",
)


# Embedding Configuration
EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "gemini-embedding-001",
)


# PostgreSQL Configuration
POSTGRES_HOST = os.getenv(
    "POSTGRES_HOST",
    "localhost",
)

POSTGRES_PORT = int(
    os.getenv("POSTGRES_PORT", "5432")
)

POSTGRES_DB = os.getenv(
    "POSTGRES_DB",
    "langchain",
)

POSTGRES_USER = os.getenv(
    "POSTGRES_USER",
    "postgres",
)

POSTGRES_PASSWORD = os.getenv(
    "POSTGRES_PASSWORD"
)


# Validate required database configuration
if not POSTGRES_PASSWORD:
    raise ValueError(
        "POSTGRES_PASSWORD is missing from the .env file."
    )


# GitHub Configuration
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")