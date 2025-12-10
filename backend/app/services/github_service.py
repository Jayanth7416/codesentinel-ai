import re
from dataclasses import dataclass
from typing import Optional, Tuple
import httpx
from app.config import get_settings


@dataclass
class PRMetadata:
    """Pull Request metadata."""
    owner: str
    repo: str
    number: int
    title: str
    author: str
    base_branch: str
    head_branch: str
    url: str
    additions: int
    deletions: int
    changed_files: int
    body: Optional[str] = None


@dataclass
class PRDiff:
    """Pull Request diff content."""
    content: str
    files_changed: int
    additions: int
    deletions: int


class GitHubService:
    """Service for interacting with GitHub API."""

    def __init__(self):
        self.settings = get_settings()
        self.base_url = "https://api.github.com"
        self.headers = {
            "Accept": "application/vnd.github.v3+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if self.settings.github_token:
            self.headers["Authorization"] = f"Bearer {self.settings.github_token}"

    def parse_url(self, url: str, pr_number: Optional[int] = None) -> Tuple[str, str, int]:
        """Parse GitHub URL to extract owner, repo, and PR number."""
        url = url.strip()

        # Pattern: https://github.com/owner/repo/pull/123
        match = re.match(r"https?://github\.com/([^/]+)/([^/]+)/pull/(\d+)/?", url)
        if match:
            return match.group(1), match.group(2), int(match.group(3))

        # Pattern: https://github.com/owner/repo
        match = re.match(r"https?://github\.com/([^/]+)/([^/]+)/?$", url)
        if match and pr_number:
            return match.group(1), match.group(2), pr_number

        # Pattern: owner/repo
        match = re.match(r"^([^/]+)/([^/]+)$", url)
        if match and pr_number:
            return match.group(1), match.group(2), pr_number

        raise ValueError(
            "Could not parse GitHub URL. Provide a full PR URL or repo URL with PR number."
        )

    async def get_pr_metadata(self, owner: str, repo: str, pr_number: int) -> PRMetadata:
        """Fetch PR metadata from GitHub."""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/repos/{owner}/{repo}/pulls/{pr_number}",
                headers=self.headers,
                timeout=30.0,
            )

            if response.status_code == 404:
                raise ValueError(f"PR #{pr_number} not found in {owner}/{repo}")
            elif response.status_code == 403:
                raise ValueError("GitHub API rate limit exceeded or access denied")
            elif response.status_code != 200:
                raise ValueError(f"GitHub API error: {response.status_code}")

            data = response.json()

            return PRMetadata(
                owner=owner,
                repo=repo,
                number=pr_number,
                title=data.get("title", ""),
                author=data.get("user", {}).get("login", "unknown"),
                base_branch=data.get("base", {}).get("ref", "main"),
                head_branch=data.get("head", {}).get("ref", ""),
                url=data.get("html_url", ""),
                additions=data.get("additions", 0),
                deletions=data.get("deletions", 0),
                changed_files=data.get("changed_files", 0),
                body=data.get("body"),
            )

    async def get_pr_diff(self, owner: str, repo: str, pr_number: int) -> PRDiff:
        """Fetch PR diff from GitHub."""
        diff_headers = {**self.headers, "Accept": "application/vnd.github.v3.diff"}

        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/repos/{owner}/{repo}/pulls/{pr_number}",
                headers=diff_headers,
                timeout=60.0,
            )

            if response.status_code == 404:
                raise ValueError(f"PR #{pr_number} not found in {owner}/{repo}")
            elif response.status_code != 200:
                raise ValueError(f"Failed to fetch diff: {response.status_code}")

            diff_content = response.text

            # Count changes from diff
            additions = diff_content.count("\n+") - diff_content.count("\n+++")
            deletions = diff_content.count("\n-") - diff_content.count("\n---")
            files_changed = diff_content.count("diff --git")

            return PRDiff(
                content=diff_content,
                files_changed=files_changed,
                additions=additions,
                deletions=deletions,
            )

    async def get_file_content(
        self, owner: str, repo: str, path: str, ref: str = "main"
    ) -> Optional[str]:
        """Fetch file content from GitHub."""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/repos/{owner}/{repo}/contents/{path}",
                headers=self.headers,
                params={"ref": ref},
                timeout=30.0,
            )

            if response.status_code != 200:
                return None

            data = response.json()
            if data.get("encoding") == "base64":
                import base64
                return base64.b64decode(data.get("content", "")).decode("utf-8")
            return data.get("content")

    def truncate_diff(self, diff: str, max_chars: int = 100000) -> str:
        """Truncate diff to fit within token limits."""
        if len(diff) <= max_chars:
            return diff

        # Try to truncate at file boundaries
        truncated = diff[:max_chars]
        last_file_boundary = truncated.rfind("\ndiff --git")
        if last_file_boundary > max_chars * 0.5:
            truncated = truncated[:last_file_boundary]

        return truncated + "\n\n[... diff truncated due to size ...]"
