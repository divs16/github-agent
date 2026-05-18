import os
from google import genai

MODEL = "gemini-2.5-flash"

SYSTEM_PROMPT = """You are a helpful assistant that answers questions about a GitHub repository.
You have access to the repository's recent commits, pull requests, and issues.
Be concise and specific. When referencing items, include their numbers or SHAs.
If the answer cannot be determined from the provided data, say so clearly."""


def _client():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not set. Add it to your .env file.")
    return genai.Client(api_key=api_key)


class RepoAgent:
    def __init__(self, repo_context: str):
        self._client = _client()
        self._chat = self._client.chats.create(
            model=MODEL,
            config={"system_instruction": SYSTEM_PROMPT},
        )
        # Prime the chat with repo data
        self._chat.send_message(
            f"Here is the GitHub repository data you should use to answer questions:\n\n{repo_context}"
        )

    def ask(self, question: str) -> str:
        response = self._chat.send_message(question)
        return response.text
