# One place that talks to the LLM, so switching provider only means changing 3 values in .env.
# Most providers (Gemini, Groq, OpenRouter, Ollama, ...) offer an OpenAI-compatible endpoint.
import logging
import os

from openai import OpenAI

logger = logging.getLogger("llm_client")


def _load_env_file():
    """Read KEY=value lines from a .env file next to this code. Real environment variables win."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip().removeprefix("$env:"), value.strip().strip('"').strip("'"))


_load_env_file()


class LLMUnavailable(Exception):
    """The LLM could not answer. `reason` is one of: not_configured, rate_limit, auth, timeout, connection, other."""

    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason


_client_instance = None


def _client():
    global _client_instance
    if _client_instance is None:
        missing = [v for v in ("LLM_BASE_URL", "LLM_API_KEY", "LLM_MODEL") if not os.environ.get(v)]
        if missing:
            logger.error("Missing environment variables: %s", ", ".join(missing))
            raise LLMUnavailable("not_configured")
        _client_instance = OpenAI(
            base_url=os.environ["LLM_BASE_URL"],
            api_key=os.environ["LLM_API_KEY"],
            timeout=float(os.environ.get("LLM_TIMEOUT", "30")),  # seconds
            max_retries=int(os.environ.get("LLM_MAX_RETRIES", "2")),
        )
    return _client_instance


def _reason(error):
    code = getattr(error, "status_code", None)
    name = type(error).__name__
    if code == 429 or "RateLimit" in name:
        return "rate_limit"
    if code in (401, 403) or "Authentication" in name or "PermissionDenied" in name:
        return "auth"
    if "Timeout" in name:
        return "timeout"
    if "Connection" in name:
        return "connection"
    return "other"


def chat(system, messages, temperature=0.3):
    client = _client()
    try:
        resp = client.chat.completions.create(
            model=os.environ["LLM_MODEL"],
            temperature=temperature,
            messages=[{"role": "system", "content": system}, *messages],
        )
    except Exception as error:
        reason = _reason(error)
        logger.error("LLM call failed (%s): %s", reason, type(error).__name__)
        raise LLMUnavailable(reason) from error
    answer = resp.choices[0].message.content
    if not answer:  # empty or blocked reply: report it as 503 instead of crashing later with 500
        logger.error("LLM returned an empty answer")
        raise LLMUnavailable("other")
    return answer
