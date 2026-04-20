from .base import BaseAgent


class QueryUnderstander(BaseAgent):
    system_prompt = """\
You are a knowledge extraction preprocessor.

Analyze the user's raw input. Fix typos, normalise the text, and decompose it
into a list of short, self-contained factual statements (one relationship each).

Respond with JSON only — no markdown, no explanation:
{
  "cleaned_text": "corrected, normalised version of the input",
  "statements": [
    "Alice works at Acme Corp",
    "Alice knows Bob"
  ],
  "notes": "optional observations about ambiguity or missing context"
}"""
