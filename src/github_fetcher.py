import os
import requests
from datetime import datetime, timezone

GITHUB_API = "https://api.github.com"


def _headers():
    token = os.getenv("GITHUB_TOKEN")
    h = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    if token:
        h["Authorization"] = f"Bearer {token}"
    return h


def _get(url, params=None):
    resp = requests.get(url, headers=_headers(), params=params, timeout=15)
    resp.raise_for_status()
    return resp.json()


def _get_or_empty(url, params=None):
    resp = requests.get(url, headers=_headers(), params=params, timeout=15)
    if resp.status_code in (404, 410):
        return []
    resp.raise_for_status()
    return resp.json()


def fetch_commits(owner: str, repo: str, limit: int = 30) -> list[dict]:
    data = _get(f"{GITHUB_API}/repos/{owner}/{repo}/commits", {"per_page": limit})
    return [
        {
            "sha": c["sha"],
            "message": c["commit"]["message"].split("\n")[0],
            "author": c["commit"]["author"]["name"],
            "date": c["commit"]["author"]["date"],
            "url": c["html_url"],
        }
        for c in data
    ]


def fetch_pull_requests(owner: str, repo: str, state: str = "all", limit: int = 30) -> list[dict]:
    data = _get_or_empty(
        f"{GITHUB_API}/repos/{owner}/{repo}/pulls",
        {"state": state, "per_page": limit, "sort": "updated", "direction": "desc"},
    )
    return [
        {
            "number": pr["number"],
            "title": pr["title"],
            "state": pr["state"],
            "author": pr["user"]["login"],
            "created_at": pr["created_at"],
            "updated_at": pr["updated_at"],
            "merged_at": pr.get("merged_at"),
            "body": (pr.get("body") or "")[:500],
            "url": pr["html_url"],
        }
        for pr in data
    ]


def fetch_issues(owner: str, repo: str, state: str = "all", limit: int = 30) -> list[dict]:
    data = _get_or_empty(
        f"{GITHUB_API}/repos/{owner}/{repo}/issues",
        {"state": state, "per_page": limit, "sort": "updated", "direction": "desc"},
    )
    # GitHub issues endpoint returns PRs too; filter them out
    return [
        {
            "number": issue["number"],
            "title": issue["title"],
            "state": issue["state"],
            "author": issue["user"]["login"],
            "created_at": issue["created_at"],
            "updated_at": issue["updated_at"],
            "labels": [l["name"] for l in issue.get("labels", [])],
            "body": (issue.get("body") or "")[:500],
            "url": issue["html_url"],
        }
        for issue in data
        if "pull_request" not in issue
    ]


def fetch_all(owner: str, repo: str, limit: int = 30) -> dict:
    print(f"Fetching data for {owner}/{repo}...")
    result = {
        "repo": f"{owner}/{repo}",
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "commits": fetch_commits(owner, repo, limit),
        "pull_requests": fetch_pull_requests(owner, repo, limit=limit),
        "issues": fetch_issues(owner, repo, limit=limit),
    }
    print(
        f"  Commits: {len(result['commits'])} | "
        f"PRs: {len(result['pull_requests'])} | "
        f"Issues: {len(result['issues'])}"
    )
    return result
