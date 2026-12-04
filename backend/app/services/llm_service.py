
import json
import logging
import httpx

from app.database import settings


logger = logging.getLogger(__name__)

OLLAMA_MODEL = "qwen3.5:4b"

TIMEOUT = httpx.Timeout(
    timeout=600.0,
    connect=10.0,
    read=600.0,
    write=30.0,
    pool=10.0
)


async def generate_json(prompt: str) -> dict:
    """
    Sends a prompt to the local Ollama model
    and returns its response as a Python dictionary.
    """

    url = f"{settings.OLLAMA_URL.rstrip('/')}/api/chat"

    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "format": "json",
        "stream": False,
        "think": False,
        "keep_alive": "10m",
        "options": {
            "temperature": 0,
            "num_ctx": 4096,
            "num_predict": 1500
        }
    }

    try:
        async with httpx.AsyncClient(timeout=TIMEOUT) as client:
            response = await client.post(
                url,
                json=payload
            )

            response.raise_for_status()
            result = response.json()

        message = result.get("message", {})
        content = message.get("content", "")

        if not isinstance(content, str) or not content.strip():
            logger.error(
                "Ollama returned empty content. "
                "Done reason: %s",
                result.get("done_reason")
            )

            raise RuntimeError(
                "Ollama returned an empty response."
            )

        try:
            parsed_result = json.loads(content)

        except json.JSONDecodeError as exc:
            logger.error(
                "Ollama returned invalid JSON. "
                "Response length: %s characters. "
                "Done reason: %s",
                len(content),
                result.get("done_reason")
            )

            raise RuntimeError(
                "Ollama returned an invalid JSON response."
            ) from exc

        if not isinstance(parsed_result, dict):
            raise RuntimeError(
                "Ollama response must be a JSON object."
            )

        return parsed_result

    except httpx.ConnectError as exc:
        raise RuntimeError(
            "Cannot connect to Ollama. "
            "Make sure Ollama is running."
        ) from exc

    except httpx.TimeoutException as exc:
        raise RuntimeError(
            "Ollama took too long to respond. "
            "Check model performance and available memory."
        ) from exc

    except httpx.HTTPStatusError as exc:
        logger.error(
            "Ollama HTTP error: %s",
            exc.response.status_code
        )

        raise RuntimeError(
            f"Ollama API error: {exc.response.status_code}"
        ) from exc
