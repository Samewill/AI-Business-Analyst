"""Construction helpers for the Google Gemini chat model."""

from pydantic import SecretStr
from langchain_google_genai import ChatGoogleGenerativeAI

from app.config import ConfigurationError, Settings


def build_gemini_client(settings: Settings) -> ChatGoogleGenerativeAI:
    """Create a LangChain chat client for Google Gemini."""
    # Reuse the inception_api_key env var for Gemini API key
    if not settings.inception_api_key:
        raise ConfigurationError(
            "INCEPTION_API_KEY is required (used for Gemini API key)."
        )
    
    return ChatGoogleGenerativeAI(
        model=settings.inception_model or "gemini-2.0-flash-exp",
        google_api_key=SecretStr(settings.inception_api_key),
        temperature=0,
        max_retries=0,
        timeout=settings.llm_call_timeout_seconds,
        max_output_tokens=8000,
    )
