"""
GitHub API Client

Thin wrapper around just the GitHub REST endpoints
patch-diff-analyzer needs (commit/PR diffs, repo tree, raw file
content, repo search, recent commits). Uses httpx, already a
project dependency - no PyGithub.
"""

from __future__ import annotations

import httpx


class GitHubAPIError(RuntimeError):
    pass


class GitHubClient:

    BASE_URL = "https://api.github.com"

    def __init__(
        self,
        token: str | None = None,
        timeout: float = 20.0,
    ) -> None:

        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }

        if token:

            headers["Authorization"] = f"Bearer {token}"

        self.client = httpx.Client(
            headers=headers,
            timeout=timeout,
            follow_redirects=True,
        )

    def _get(
        self,
        path: str,
        **params,
    ) -> httpx.Response:

        response = self.client.get(
            f"{self.BASE_URL}{path}",
            params=params or None,
        )

        if (
            response.status_code == 403
            and "rate limit" in response.text.lower()
        ):

            raise GitHubAPIError(
                "GitHub API rate limit exceeded. Pass --github-token "
                "(or set GITHUB_TOKEN) to raise the limit."
            )

        if response.status_code == 404:

            raise GitHubAPIError(
                f"Not found: {path}"
            )

        response.raise_for_status()

        return response

    def get_default_branch(
        self,
        owner: str,
        repo: str,
    ) -> str:

        data = self._get(
            f"/repos/{owner}/{repo}",
        ).json()

        return data["default_branch"]

    def get_commit(
        self,
        owner: str,
        repo: str,
        sha: str,
    ) -> dict:
        """
        Note: GitHub truncates the "files" list on commits that
        touch an unusually large number of files. For such commits,
        prefer analyzing via a PR instead (paginated, no truncation).
        """

        return self._get(
            f"/repos/{owner}/{repo}/commits/{sha}",
        ).json()

    def get_recent_commits(
        self,
        owner: str,
        repo: str,
        limit: int = 50,
    ) -> list[dict]:

        return self._get(
            f"/repos/{owner}/{repo}/commits",
            per_page=min(limit, 100),
        ).json()

    def get_pull_files(
        self,
        owner: str,
        repo: str,
        number: int,
    ) -> list[dict]:

        files: list[dict] = []

        page = 1

        while True:

            batch = self._get(
                f"/repos/{owner}/{repo}/pulls/{number}/files",
                per_page=100,
                page=page,
            ).json()

            if not batch:
                break

            files.extend(batch)

            if len(batch) < 100:
                break

            page += 1

        return files

    def get_tree(
        self,
        owner: str,
        repo: str,
        ref: str,
    ) -> tuple[list[dict], bool]:

        data = self._get(
            f"/repos/{owner}/{repo}/git/trees/{ref}",
            recursive=1,
        ).json()

        return (
            data.get("tree", []),
            data.get("truncated", False),
        )

    def get_raw_file(
        self,
        owner: str,
        repo: str,
        ref: str,
        path: str,
    ) -> str | None:

        try:

            response = self.client.get(
                f"{self.BASE_URL}/repos/{owner}/{repo}/contents/{path}",
                params={"ref": ref},
                headers={"Accept": "application/vnd.github.raw"},
            )

        except Exception:

            return None

        if response.status_code != 200:

            return None

        try:

            return response.text

        except Exception:

            return None

    def search_repository_by_homepage(
        self,
        domain: str,
    ) -> str | None:
        """
        Searches GitHub repositories whose "homepage" field mentions
        the given domain. Used as a fallback when no GitHub link was
        found anywhere during crawling/JS analysis.
        """

        data = self._get(
            "/search/repositories",
            q=f'"{domain}" in:homepage',
            sort="stars",
            order="desc",
            per_page=5,
        ).json()

        for item in data.get("items", []):

            homepage = (item.get("homepage") or "").lower()

            if domain in homepage:

                return item["full_name"]

        return None

    def close(self) -> None:

        self.client.close()