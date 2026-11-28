import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

# Sarvam exposes an OpenAI-compatible chat endpoint, so we can reuse ChatOpenAI.
# The same SARVAM_API_KEY used for speech-to-text also powers the LLM stage.
DEFAULT_BASE_URL = "https://api.sarvam.ai/v1"
DEFAULT_MODEL = "sarvam-105b-conversations"


def get_llm(temperature: float = 0.3) -> ChatOpenAI:
    api_key = os.getenv("SARVAM_API_KEY")
    if not api_key:
        raise RuntimeError("SARVAM_API_KEY is not set in environment / .env")

    return ChatOpenAI(
        model=os.getenv("LLM_MODEL", DEFAULT_MODEL),
        api_key=api_key,
        base_url=os.getenv("LLM_BASE_URL", DEFAULT_BASE_URL),
        temperature=temperature,
        max_tokens=int(os.getenv("LLM_MAX_TOKENS", "4096")),
        default_headers={"api-subscription-key": api_key},
    )
