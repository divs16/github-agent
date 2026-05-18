import json
import os
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"


def _repo_path(repo: str) -> Path:
    safe = repo.replace("/", "__")
    return DATA_DIR / f"{safe}.json"


def save(data: dict) -> Path:
    DATA_DIR.mkdir(exist_ok=True)
    path = _repo_path(data["repo"])
    path.write_text(json.dumps(data, indent=2))
    print(f"Saved to {path}")
    return path


def load(repo: str) -> dict | None:
    path = _repo_path(repo)
    if not path.exists():
        return None
    return json.loads(path.read_text())


def list_repos() -> list[str]:
    DATA_DIR.mkdir(exist_ok=True)
    return [p.stem.replace("__", "/") for p in DATA_DIR.glob("*.json")]


def build_context(data: dict) -> str:
    lines = [f"Repository: {data['repo']}", f"Data fetched at: {data['fetched_at']}", ""]

    lines.append(f"## Recent Commits ({len(data['commits'])} shown)")
    for c in data["commits"]:
        lines.append(f"- [{c['sha'][:7]}] {c['date'][:10]} by {c['author']}: {c['message']}")

    lines.append(f"\n## Pull Requests ({len(data['pull_requests'])} shown)")
    for pr in data["pull_requests"]:
        merged = " [MERGED]" if pr.get("merged_at") else ""
        lines.append(
            f"- #{pr['number']} [{pr['state']}{merged}] {pr['title']} "
            f"(by {pr['author']}, updated {pr['updated_at'][:10]})"
        )
        if pr["body"]:
            lines.append(f"  Description: {pr['body'][:200]}")

    lines.append(f"\n## Issues ({len(data['issues'])} shown)")
    for issue in data["issues"]:
        labels = f" [{', '.join(issue['labels'])}]" if issue["labels"] else ""
        lines.append(
            f"- #{issue['number']} [{issue['state']}]{labels} {issue['title']} "
            f"(by {issue['author']}, updated {issue['updated_at'][:10]})"
        )
        if issue["body"]:
            lines.append(f"  Description: {issue['body'][:200]}")

    return "\n".join(lines)
