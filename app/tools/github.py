
from langchain.tools import tool

from app.integrations.github_client import GitHubClient


github = GitHubClient()


@tool
def list_github_repositories(limit: int = 10) -> list[dict]:
    """List repositories accessible to the authenticated GitHub user.

    Args:
        limit: Maximum number of repositories to return (1-100).
    """
    return github.list_repositories(limit=limit)


@tool
def get_github_repository_details(
    owner: str,
    repo: str,
) -> dict:
    """Get details about a GitHub repository.

    Args:
        owner: GitHub repository owner's username.
        repo: Repository name.
    """
    return github.get_repository_details(
        owner=owner,
        repo=repo,
    )


@tool
def list_github_repository_files(
    owner: str,
    repo: str,
    path: str = "",
) -> list[dict]:
    """List files and directories in a GitHub repository path.

    Args:
        owner: GitHub repository owner's username.
        repo: Repository name.
        path: Directory path. Empty string means repository root.
    """
    return github.list_repository_files(
        owner=owner,
        repo=repo,
        path=path,
    )


@tool
def read_github_file(
    owner: str,
    repo: str,
    path: str,
) -> str:
    """Read a text file from a GitHub repository.

    Only files up to 1 MB are allowed.

    Args:
        owner: GitHub repository owner's username.
        repo: Repository name.
        path: File path inside the repository.
    """
    return github.read_file(
        owner=owner,
        repo=repo,
        path=path,
    )
