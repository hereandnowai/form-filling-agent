"""Ollama LLM connection wrapper using langchain-ollama."""

from __future__ import annotations

from langchain_ollama import ChatOllama

from src.utils.config import OLLAMA_BASE_URL, OLLAMA_MODEL
from src.utils.logger import get_logger

logger = get_logger(__name__)


def get_llm(
    model: str | None = None,
    base_url: str | None = None,
    temperature: float = 0.0,
) -> ChatOllama:
    """Create a ChatOllama instance connected to the local Ollama server.

    Args:
        model: Model name override. Defaults to OLLAMA_MODEL from env.
        base_url: Ollama server URL override. Defaults to OLLAMA_BASE_URL from env.
        temperature: Sampling temperature. 0.0 for deterministic output.

    Returns:
        A configured ChatOllama instance implementing the Runnable interface.
    """
    _model = model or OLLAMA_MODEL
    _base_url = base_url or OLLAMA_BASE_URL

    logger.info("Connecting to Ollama at %s with model %s", _base_url, _model)

    return ChatOllama(
        model=_model,
        base_url=_base_url,
        temperature=temperature,
    )
