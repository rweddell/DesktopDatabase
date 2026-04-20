import json
import logging
import ollama

MODEL = "llama3"
logger = logging.getLogger(__name__)


class BaseAgent:
    """Calls Ollama with a focused system prompt and returns parsed JSON."""

    system_prompt: str = ""

    async def run(self, user_message: str) -> dict:
        client = ollama.AsyncClient()
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_message},
        ]

        response = await client.chat(
            model=MODEL,
            messages=messages,
            format="json",
            options={"temperature": 0},
        )
        raw = response.message.content
        logger.debug("%s raw output: %s", self.__class__.__name__, raw)

        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            logger.warning("%s returned invalid JSON — retrying", self.__class__.__name__)
            retry = await client.chat(
                model=MODEL,
                messages=[
                    *messages,
                    {"role": "assistant", "content": raw},
                    {
                        "role": "user",
                        "content": (
                            "Your previous response was not valid JSON. "
                            "Reply with valid JSON only — no explanation, no markdown."
                        ),
                    },
                ],
                format="json",
                options={"temperature": 0},
            )
            return json.loads(retry.message.content)
