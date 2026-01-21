"""Base agent class and shared state definitions."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any
from uuid import UUID

from pydantic import BaseModel


class CEFRLevel(str, Enum):
    """Common European Framework of Reference language levels."""

    A1 = "A1"  # Beginner
    A2 = "A2"  # Elementary
    B1 = "B1"  # Intermediate
    B2 = "B2"  # Upper Intermediate
    C1 = "C1"  # Advanced
    C2 = "C2"  # Proficient


class SkillType(str, Enum):
    """Language skill categories."""

    SPEAKING = "speaking"
    WRITING = "writing"
    READING = "reading"
    LISTENING = "listening"
    GRAMMAR = "grammar"
    VOCABULARY = "vocabulary"


class AgentConfig(BaseModel):
    """Configuration for agent initialization."""

    model: str = "gpt-4o"
    temperature: float = 0.7
    max_tokens: int = 2000
    timeout: int = 60


@dataclass
class LearnerState:
    """Represents the current state of a learning session.

    This state flows through the agent graph and accumulates
    information as the learner progresses through exercises.
    """

    # Identity
    user_id: UUID
    session_id: UUID

    # Learning context
    current_level: CEFRLevel = CEFRLevel.A1
    target_exam: str | None = None
    current_module: str | None = None
    current_skill: SkillType | None = None

    # Session progress
    interaction_history: list[dict[str, Any]] = field(default_factory=list)
    current_exercise: dict[str, Any] | None = None
    exercise_results: list[dict[str, Any]] = field(default_factory=list)

    # Performance tracking
    weak_areas: list[str] = field(default_factory=list)
    performance_metrics: dict[str, float] = field(default_factory=dict)

    # Agent state
    next_action: str | None = None
    feedback_pending: str | None = None
    error: str | None = None

    def add_interaction(self, role: str, content: str, **metadata: Any) -> None:
        """Add an interaction to history."""
        self.interaction_history.append({
            "role": role,
            "content": content,
            **metadata,
        })

    def record_result(
        self,
        exercise_id: str,
        is_correct: bool,
        score: float,
        feedback: str,
    ) -> None:
        """Record exercise result."""
        self.exercise_results.append({
            "exercise_id": exercise_id,
            "is_correct": is_correct,
            "score": score,
            "feedback": feedback,
        })


@dataclass
class AgentResponse:
    """Standard response from any agent."""

    content: str
    response_type: str = "text"  # text, exercise, audio, feedback
    metadata: dict[str, Any] = field(default_factory=dict)
    next_state: LearnerState | None = None


class BaseAgent(ABC):
    """Abstract base class for all agents in the system."""

    def __init__(self, config: AgentConfig | None = None) -> None:
        self.config = config or AgentConfig()

    @property
    @abstractmethod
    def name(self) -> str:
        """Agent identifier for logging and routing."""
        ...

    @property
    @abstractmethod
    def system_prompt(self) -> str:
        """System prompt defining agent behavior."""
        ...

    @abstractmethod
    async def process(self, state: LearnerState) -> LearnerState:
        """Process current state and return updated state.

        Args:
            state: Current learner state.

        Returns:
            Updated learner state after processing.
        """
        ...

    def _build_messages(
        self,
        state: LearnerState,
        user_message: str | None = None,
    ) -> list[dict[str, str]]:
        """Build message list for LLM call."""
        messages = [{"role": "system", "content": self.system_prompt}]

        # Add relevant interaction history
        for interaction in state.interaction_history[-10:]:
            messages.append({
                "role": interaction["role"],
                "content": interaction["content"],
            })

        if user_message:
            messages.append({"role": "user", "content": user_message})

        return messages
