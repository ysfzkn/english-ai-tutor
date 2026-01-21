"""OpenTelemetry instrumentation for distributed tracing.

Provides trace context propagation across services and
detailed span attributes for learning session analysis.
"""

from collections.abc import Generator
from contextlib import contextmanager
from typing import Any

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.trace import Status, StatusCode, Tracer

from src.core.config import settings

_tracer: Tracer | None = None


def setup_telemetry() -> None:
    """Initialize OpenTelemetry tracing."""
    if not settings.enable_tracing:
        return

    resource = Resource.create(
        {
            "service.name": settings.app_name,
            "service.version": settings.app_version,
            "deployment.environment": settings.environment,
        }
    )

    provider = TracerProvider(resource=resource)
    exporter = OTLPSpanExporter(endpoint=settings.otlp_endpoint, insecure=True)
    provider.add_span_processor(BatchSpanProcessor(exporter))
    trace.set_tracer_provider(provider)

    global _tracer
    _tracer = trace.get_tracer(settings.app_name)


def get_tracer() -> Tracer:
    """Get the application tracer instance."""
    global _tracer
    if _tracer is None:
        _tracer = trace.get_tracer(settings.app_name)
    return _tracer


def instrument_fastapi(app: Any) -> None:
    """Instrument FastAPI application with OpenTelemetry."""
    if settings.enable_tracing:
        FastAPIInstrumentor.instrument_app(app)


@contextmanager
def trace_span(
    name: str,
    attributes: dict[str, Any] | None = None,
) -> Generator[trace.Span, None, None]:
    """Create a traced span context manager.

    Args:
        name: Span name describing the operation.
        attributes: Optional span attributes for filtering.

    Yields:
        Active span for the operation.
    """
    tracer = get_tracer()
    with tracer.start_as_current_span(name, attributes=attributes or {}) as span:
        try:
            yield span
        except Exception as e:
            span.set_status(Status(StatusCode.ERROR, str(e)))
            span.record_exception(e)
            raise


class LearningSessionTracer:
    """Specialized tracer for learning session operations."""

    @staticmethod
    @contextmanager
    def trace_session(
        session_id: str,
        user_id: str,
        module: str,
    ) -> Generator[trace.Span, None, None]:
        """Trace an entire learning session."""
        with trace_span(
            "learning_session",
            {
                "session.id": session_id,
                "user.id": user_id,
                "learning.module": module,
            },
        ) as span:
            yield span

    @staticmethod
    @contextmanager
    def trace_interaction(
        interaction_type: str,
        exercise_id: str | None = None,
    ) -> Generator[trace.Span, None, None]:
        """Trace a single learning interaction."""
        attrs = {"interaction.type": interaction_type}
        if exercise_id:
            attrs["exercise.id"] = exercise_id

        with trace_span(f"interaction.{interaction_type}", attrs) as span:
            yield span

    @staticmethod
    @contextmanager
    def trace_llm_call(
        agent: str,
        model: str | None = None,
    ) -> Generator[trace.Span, None, None]:
        """Trace an LLM API call."""
        attrs = {"llm.agent": agent}
        if model:
            attrs["llm.model"] = model

        with trace_span("llm_call", attrs) as span:
            yield span
