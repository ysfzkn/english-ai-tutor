"""Prometheus metrics for application monitoring.

Defines counters, histograms, and gauges for tracking
learning progress, API performance, and system health.
"""

from prometheus_client import Counter, Gauge, Histogram

# HTTP request metrics
http_requests_total = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"],
)

http_request_duration = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration",
    ["method", "endpoint"],
    buckets=[0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0],
)

# Learning session metrics
sessions_total = Counter(
    "learning_sessions_total",
    "Total learning sessions started",
    ["module", "skill", "level"],
)

sessions_active = Gauge(
    "learning_sessions_active",
    "Currently active learning sessions",
)

session_duration = Histogram(
    "learning_session_duration_seconds",
    "Learning session duration",
    ["module"],
    buckets=[60, 300, 600, 900, 1800, 3600],
)

# Interaction metrics
interactions_total = Counter(
    "learning_interactions_total",
    "Total learning interactions",
    ["type", "skill", "correct"],
)

interaction_latency = Histogram(
    "learning_interaction_latency_seconds",
    "Time to process learning interaction",
    ["type"],
    buckets=[0.1, 0.5, 1.0, 2.0, 5.0, 10.0],
)

# Vocabulary metrics
vocabulary_reviews_total = Counter(
    "vocabulary_reviews_total",
    "Total vocabulary card reviews",
    ["quality"],
)

vocabulary_cards_due = Gauge(
    "vocabulary_cards_due",
    "Vocabulary cards due for review",
    ["user_id"],
)

# LLM metrics
llm_requests_total = Counter(
    "llm_requests_total",
    "Total LLM API requests",
    ["provider", "model", "agent"],
)

llm_tokens_total = Counter(
    "llm_tokens_total",
    "Total LLM tokens used",
    ["provider", "model", "type"],  # type: prompt/completion
)

llm_latency = Histogram(
    "llm_request_duration_seconds",
    "LLM request duration",
    ["provider", "model"],
    buckets=[0.5, 1.0, 2.0, 5.0, 10.0, 30.0, 60.0],
)

# Speech metrics
speech_requests_total = Counter(
    "speech_requests_total",
    "Total speech processing requests",
    ["type"],  # stt/tts/pronunciation
)

speech_duration = Histogram(
    "speech_audio_duration_seconds",
    "Audio duration processed",
    ["type"],
    buckets=[1, 5, 10, 30, 60, 120],
)
