"""
BEFORE state — fragile prototype (do NOT ship this).

Problems:
- API key hard-coded / missing
- No HTTP API, no schema, no health check
- No logging, retries, timeouts, or config management
- Cannot scale beyond one laptop process
"""

import os
import sys

# Pretend key left in source control — anti-pattern
API_KEY = os.getenv("OPENAI_API_KEY", "sk-hardcoded-example-do-not-use")


def ask(prompt: str) -> str:
    # Fake "LLM call" so the demo runs offline
    return (
        f"[prototype reply] You asked: {prompt!r}. "
        "I only know generic public facts — no enterprise documents, "
        "no auth, no logging, and I will fail under load."
    )


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "What is our GPU cooling policy?"
    print(ask(question))
