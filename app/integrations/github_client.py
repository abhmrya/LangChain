
import json
import urllib.request
import urllib.error

from app.config import GITHUB_TOKEN


class GitHubClient:
    """Client for communicating with the GitHub REST API."""

    BASE_URL = "https://api.github.com"

    def __init__(self):
        if not GITHUB_TOKEN:
            raise ValueError(
                "GITHUB_TOKEN is missing from the .env file."
            )

        self.headers = {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {GITHUB_TOKEN}",
            "X-GitHub-Api-Version": "2022-11-28",
        }

    def _request(self, endpoint: str):
        """Send an authenticated GET request to GitHub."""

        url = f"{self.BASE_URL}{endpoint}"

        request = urllib.request.Request(
            url,
            headers=self.headers,
            method="GET",
        )

        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                return json.loads(
                    response.read().decode("utf-8")
                )

        except urllib.error.HTTPError as error:
            raise RuntimeError(
                f"GitHub API returned HTTP {error.code}: "
                f"{error.reason}"
            ) from error

        except urllib.error.URLError as error:
            raise RuntimeError(
                f"Unable to connect to GitHub: {error.reason}"
            ) from error

    def list_repositories(self, limit: int = 10):
        """Return repositories accessible to the authenticated user."""

        if not 1 <= limit <= 100:
            raise ValueError("Limit must be between 1 and 100.")

        return self._request(
            f"/user/repos?per_page={limit}&sort=updated"
        )


    def get_repository_details(self, owner: str, repo: str):
        """Return details of a specific repository."""

        return self._request(
            f"/repos/{owner}/{repo}"
        )

    def list_repository_files(
        self,
        owner: str,
        repo: str,
        path: str = "",
    ):
        """List files and directories in a repository path."""

        endpoint = f"/repos/{owner}/{repo}/contents/{path}"

        return self._request(endpoint)



    def read_file(self, owner: str, repo: str, path: str):
        """Read the contents of a file from a GitHub repository."""

        import base64

        file_data = self._request(
            f"/repos/{owner}/{repo}/contents/{path}"
        )

        if file_data.get("type") != "file":
            raise ValueError("The requested path is not a file.")

        if file_data.get("encoding") != "base64":
            raise ValueError("Unsupported file encoding.")

        content = base64.b64decode(
            file_data["content"]
        ).decode("utf-8")

        return content



    def read_file(
        self,
        owner: str,
        repo: str,
        path: str,
        max_size: int = 1_000_000,
    ):
        """Read a file with a maximum size limit."""

        import base64

        if not 1 <= max_size <= 1_000_000:
            raise ValueError(
                "max_size must be between 1 and 1,000,000 bytes."
            )

        file_data = self._request(
            f"/repos/{owner}/{repo}/contents/{path}"
        )

        if file_data.get("type") != "file":
            raise ValueError("The requested path is not a file.")

        if file_data.get("size", 0) > max_size:
            raise ValueError(
                f"File exceeds the maximum allowed size of {max_size} bytes."
            )

        if file_data.get("encoding") != "base64":
            raise ValueError("Unsupported file encoding.")

        content = base64.b64decode(
            file_data["content"]
        ).decode("utf-8")

        return content
