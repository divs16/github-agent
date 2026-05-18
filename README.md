# GitHub Agent

A command-line tool that fetches commits, pull requests, and issues from any GitHub repository and lets you ask questions about them using the Gemini AI API.

## How it works

1. **Fetch** — pulls recent commits, PRs, and issues from GitHub and stores them as a local JSON snapshot
2. **Ask** — starts an interactive chat session where you ask questions in plain English and Gemini answers based on the snapshot

## Requirements

- Python 3.11+
- A [Gemini API key](https://aistudio.google.com) (free tier works)
- A GitHub personal access token (optional, but raises rate limits from 60 to 5000 req/hr)

## Setup

```bash
git clone https://github.com/divyanshisharma/github-agent.git
cd github-agent
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and fill in your keys:

```
GITHUB_TOKEN=your_github_personal_access_token   # optional
GEMINI_API_KEY=your_gemini_api_key               # required
```

## Usage

### Fetch data from a repository

```bash
python main.py fetch <owner/repo>
python main.py fetch microsoft/vscode
python main.py fetch torvalds/linux --limit 50   # default is 30
```

### Ask questions about a repository

```bash
python main.py ask <owner/repo>
python main.py ask microsoft/vscode
```

Then type questions at the prompt:

```
You: Who has been most active in recent commits?
You: Are there any open bug issues?
You: Summarize what the recent pull requests are about
You: quit
```

The session maintains conversation history, so follow-up questions work naturally.

### List stored repositories

```bash
python main.py list
```

## Project structure

```
github-agent/
├── src/
│   ├── github_fetcher.py   # GitHub REST API calls
│   ├── storage.py          # JSON persistence and context builder
│   └── agent.py            # Gemini chat agent
├── data/                   # Stored repository snapshots
├── main.py                 # CLI entry point
├── requirements.txt
└── .env.example
```

## Notes

- Snapshots are stored in `data/` as JSON files. Re-run `fetch` to refresh them.
- Repositories that have issues or PRs disabled (e.g. `torvalds/linux`) are handled gracefully — those sections will simply show 0 items.
- The free Gemini tier has generous quotas and works well for this use case.
