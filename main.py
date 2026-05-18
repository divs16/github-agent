#!/usr/bin/env python3
"""GitHub Repo Q&A Agent powered by Gemini."""

import os
import sys
from dotenv import load_dotenv

load_dotenv()

from src.github_fetcher import fetch_all
from src.storage import save, load, list_repos, build_context
from src.agent import RepoAgent


def parse_repo(repo_arg: str) -> tuple[str, str]:
    if "/" not in repo_arg:
        print("Error: repo must be in 'owner/name' format (e.g. torvalds/linux)")
        sys.exit(1)
    owner, name = repo_arg.split("/", 1)
    return owner, name


def cmd_fetch(repo_arg: str, limit: int = 30):
    owner, name = parse_repo(repo_arg)
    data = fetch_all(owner, name, limit=limit)
    save(data)


def cmd_ask(repo_arg: str):
    data = load(repo_arg)
    if data is None:
        print(f"No stored data for '{repo_arg}'. Run: python main.py fetch {repo_arg}")
        sys.exit(1)

    context = build_context(data)
    agent = RepoAgent(context)

    print(f"\nAsking about {repo_arg} (data from {data['fetched_at'][:10]})")
    print("Type your question, or 'quit' to exit.\n")

    while True:
        try:
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not question:
            continue
        if question.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break

        answer = agent.ask(question)
        print(f"\nAgent: {answer}\n")


def cmd_list():
    repos = list_repos()
    if not repos:
        print("No repositories stored yet. Run: python main.py fetch <owner/repo>")
    else:
        print("Stored repositories:")
        for r in repos:
            print(f"  {r}")


def print_usage():
    print(
        """Usage:
  python main.py fetch <owner/repo> [--limit N]   Fetch and store repo data (default limit: 30)
  python main.py ask   <owner/repo>                Ask questions about a stored repo
  python main.py list                              List stored repositories

Examples:
  python main.py fetch microsoft/vscode
  python main.py ask   microsoft/vscode
  python main.py fetch torvalds/linux --limit 50"""
    )


def main():
    args = sys.argv[1:]
    if not args:
        print_usage()
        sys.exit(0)

    command = args[0]

    if command == "fetch":
        if len(args) < 2:
            print("Error: provide a repo in 'owner/name' format")
            sys.exit(1)
        limit = 30
        if "--limit" in args:
            idx = args.index("--limit")
            limit = int(args[idx + 1])
        cmd_fetch(args[1], limit=limit)

    elif command == "ask":
        if len(args) < 2:
            print("Error: provide a repo in 'owner/name' format")
            sys.exit(1)
        cmd_ask(args[1])

    elif command == "list":
        cmd_list()

    else:
        print(f"Unknown command: {command}")
        print_usage()
        sys.exit(1)


if __name__ == "__main__":
    main()
