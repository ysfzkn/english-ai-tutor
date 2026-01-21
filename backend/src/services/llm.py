"""LLM service using LiteLLM for multi-provider support."""

from collections.abc import AsyncGenerator
from dataclasses import dataclass
from typing import Any

import litellm
from litellm import acompletion

from src.core.config import settings
from src.core.logging import get_logger
from src.core.metrics import llm_latency, llm_requests_total, llm_tokens_total
from src.core.telemetry import LearningSessionTracer

logger = get_logger(__name__)

# Configure LiteLLM
litellm.set_verbose = settings.debug


@dataclass
class LLMResponse:
    """Structured LLM response."""

    content: str
    model: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    finish_reason: str


class LLMService:
    """Service for interacting with LLM providers via LiteLLM."""

    def __init__(
        self,
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> None:
        self.model = model or settings.default_model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._setup_provider()

    def _setup_provider(self) -> None:
        """Configure provider-specific settings."""
        if settings.azure_openai_endpoint and settings.azure_openai_api_key:
            # Use Azure OpenAI
            self.model = f"azure/{settings.azure_openai_deployment}"
            litellm.api_key = settings.azure_openai_api_key
            litellm.api_base = settings.azure_openai_endpoint
            litellm.api_version = settings.azure_openai_api_version
        elif settings.openai_api_key:
            # Use OpenAI directly
            litellm.api_key = settings.openai_api_key

    async def generate(
        self,
        messages: list[dict[str, str]],
        agent_name: str = "default",
        **kwargs: Any,
    ) -> LLMResponse:
        """Generate a response from the LLM.

        Args:
            messages: List of message dicts with role and content.
            agent_name: Name of calling agent for metrics.
            **kwargs: Additional parameters for the LLM call.

        Returns:
            Structured LLM response with content and metadata.
        """
        with LearningSessionTracer.trace_llm_call(agent_name, self.model):
            with llm_latency.labels(
                provider="litellm",
                model=self.model,
            ).time():
                response = await acompletion(
                    model=self.model,
                    messages=messages,
                    temperature=kwargs.get("temperature", self.temperature),
                    max_tokens=kwargs.get("max_tokens", self.max_tokens),
                )

        # Record metrics
        llm_requests_total.labels(
            provider="litellm",
            model=self.model,
            agent=agent_name,
        ).inc()

        usage = response.usage
        llm_tokens_total.labels(
            provider="litellm",
            model=self.model,
            type="prompt",
        ).inc(usage.prompt_tokens)
        llm_tokens_total.labels(
            provider="litellm",
            model=self.model,
            type="completion",
        ).inc(usage.completion_tokens)

        return LLMResponse(
            content=response.choices[0].message.content,
            model=self.model,
            prompt_tokens=usage.prompt_tokens,
            completion_tokens=usage.completion_tokens,
            total_tokens=usage.total_tokens,
            finish_reason=response.choices[0].finish_reason,
        )

    async def stream(
        self,
        messages: list[dict[str, str]],
        agent_name: str = "default",
        **kwargs: Any,
    ) -> AsyncGenerator[str, None]:
        """Stream response chunks from the LLM.

        Args:
            messages: List of message dicts with role and content.
            agent_name: Name of calling agent for metrics.
            **kwargs: Additional parameters for the LLM call.

        Yields:
            Response content chunks as they arrive.
        """
        llm_requests_total.labels(
            provider="litellm",
            model=self.model,
            agent=agent_name,
        ).inc()

        response = await acompletion(
            model=self.model,
            messages=messages,
            temperature=kwargs.get("temperature", self.temperature),
            max_tokens=kwargs.get("max_tokens", self.max_tokens),
            stream=True,
        )

        async for chunk in response:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content


# Singleton instance
_llm_service: LLMService | None = None


def get_llm_service() -> LLMService:
    """Get or create LLM service instance."""
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service
