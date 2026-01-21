"""Writing coach for essay, email, and report writing practice."""

import json
from dataclasses import dataclass
from typing import Any

from src.agents.base import AgentConfig, BaseAgent, LearnerState
from src.core.logging import get_logger
from src.services.llm import LLMService, get_llm_service

logger = get_logger(__name__)

WRITING_COACH_PROMPT = """You are an expert writing coach specializing in English academic and professional writing.

## Your Expertise:
- IELTS Writing Task 1 & Task 2
- YDS writing section
- Academic essays
- Business emails and reports
- Creative writing

## Assessment Criteria (IELTS-aligned):
1. **Task Achievement**: Addresses all parts, clear position
2. **Coherence & Cohesion**: Logical flow, paragraphing, linking
3. **Lexical Resource**: Vocabulary range and accuracy
4. **Grammatical Range**: Sentence variety, accuracy

## Feedback Approach:
- Identify patterns of errors, not just individual mistakes
- Suggest specific vocabulary upgrades
- Show before/after sentence improvements
- Explain why changes improve the writing

## Common Issues for Turkish Writers:
- Article usage (a/an/the)
- Preposition choices
- Word order in complex sentences
- Formal vs informal register
- Run-on sentences"""


@dataclass
class WritingAnalysis:
    """Result of writing analysis."""

    task_achievement: float
    coherence_cohesion: float
    lexical_resource: float
    grammatical_accuracy: float
    overall_band: float
    detailed_feedback: str
    corrections: list[dict[str, str]]
    vocabulary_suggestions: list[dict[str, str]]
    structure_feedback: str


class WritingCoach(BaseAgent):
    """Specialized coach for writing practice and assessment.

    Provides detailed feedback on essays, emails, and reports
    using IELTS-aligned assessment criteria.
    """

    def __init__(
        self,
        config: AgentConfig | None = None,
        llm: LLMService | None = None,
    ) -> None:
        super().__init__(config)
        self.llm = llm or get_llm_service()

    @property
    def name(self) -> str:
        return "writing_coach"

    @property
    def system_prompt(self) -> str:
        return WRITING_COACH_PROMPT

    async def process(self, state: LearnerState) -> LearnerState:
        """Process writing practice interaction."""
        if not state.current_exercise:
            task = await self.generate_writing_task(state)
            state.current_exercise = task
            state.add_interaction(
                role="assistant",
                content=task.get("task_description", "Write a short essay."),
                agent=self.name,
            )
        return state

    async def generate_writing_task(
        self,
        state: LearnerState,
        task_type: str = "essay",
        topic: str | None = None,
    ) -> dict[str, Any]:
        """Generate a writing task appropriate for learner's level."""
        level = state.current_level.value
        exam = state.target_exam or "general"

        prompt = f"""Generate a writing task for a {level} level learner.
Task type: {task_type}
Target exam: {exam}
Topic preference: {topic or 'any appropriate topic'}

Create a task that:
1. Is appropriate for {level} level
2. Has clear requirements and word count
3. Includes helpful planning tips

Return JSON:
{{
    "task_type": "{task_type}",
    "task_description": "Full task prompt",
    "word_limit": {{"min": 150, "max": 250}},
    "time_suggested_minutes": 30,
    "planning_tips": ["tip1", "tip2"],
    "key_vocabulary": ["useful words for this topic"],
    "structure_hint": "Suggested paragraph structure"
}}"""

        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": prompt},
        ]

        response = await self.llm.generate(messages, agent_name=self.name)

        try:
            return json.loads(response.content)
        except json.JSONDecodeError:
            return {
                "task_type": task_type,
                "task_description": response.content,
            }

    async def analyze_writing(
        self,
        state: LearnerState,
        text: str,
        task_type: str = "essay",
        target_exam: str | None = None,
    ) -> WritingAnalysis:
        """Analyze written text and provide detailed feedback.

        Args:
            state: Current learner state.
            text: The written text to analyze.
            task_type: Type of writing (essay, email, report).
            target_exam: Target exam for scoring (IELTS, YDS).

        Returns:
            Comprehensive writing analysis with scores and feedback.
        """
        level = state.current_level.value
        word_count = len(text.split())

        prompt = f"""Analyze this {level} level learner's {task_type}.
Target exam: {target_exam or 'general English'}
Word count: {word_count}

TEXT:
{text}

Provide detailed analysis as JSON:
{{
    "task_achievement": 0.0-9.0,
    "coherence_cohesion": 0.0-9.0,
    "lexical_resource": 0.0-9.0,
    "grammatical_accuracy": 0.0-9.0,
    "overall_band": 0.0-9.0,
    "summary": "Brief overall assessment",
    "strengths": ["What the learner did well"],
    "areas_for_improvement": ["Key areas to work on"],
    "corrections": [
        {{"original": "incorrect text", "corrected": "correct text", "explanation": "why"}}
    ],
    "vocabulary_upgrades": [
        {{"basic": "good", "advanced": "excellent/outstanding", "context": "in formal writing"}}
    ],
    "structure_feedback": "Feedback on organization and paragraphing",
    "coherence_feedback": "Feedback on flow and linking",
    "next_steps": ["Specific practice recommendations"]
}}"""

        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": prompt},
        ]

        response = await self.llm.generate(messages, agent_name=f"{self.name}_analyze")

        try:
            data = json.loads(response.content)
            return WritingAnalysis(
                task_achievement=data.get("task_achievement", 6.0),
                coherence_cohesion=data.get("coherence_cohesion", 6.0),
                lexical_resource=data.get("lexical_resource", 6.0),
                grammatical_accuracy=data.get("grammatical_accuracy", 6.0),
                overall_band=data.get("overall_band", 6.0),
                detailed_feedback=data.get("summary", ""),
                corrections=data.get("corrections", []),
                vocabulary_suggestions=data.get("vocabulary_upgrades", []),
                structure_feedback=data.get("structure_feedback", ""),
            )
        except json.JSONDecodeError:
            return WritingAnalysis(
                task_achievement=6.0,
                coherence_cohesion=6.0,
                lexical_resource=6.0,
                grammatical_accuracy=6.0,
                overall_band=6.0,
                detailed_feedback=response.content,
                corrections=[],
                vocabulary_suggestions=[],
                structure_feedback="",
            )

    async def improve_sentence(
        self,
        sentence: str,
        level: str = "B2",
        style: str = "formal",
    ) -> dict[str, Any]:
        """Provide improved versions of a sentence."""
        prompt = f"""Improve this sentence for a {level} level learner.
Target style: {style}

Original: "{sentence}"

Provide multiple improved versions as JSON:
{{
    "original": "{sentence}",
    "grammar_corrected": "Version with only grammar fixed",
    "vocabulary_upgraded": "Version with better vocabulary",
    "style_improved": "Version with improved style/flow",
    "explanation": "What changes were made and why"
}}"""

        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": prompt},
        ]

        response = await self.llm.generate(messages, agent_name=f"{self.name}_improve")

        try:
            return json.loads(response.content)
        except json.JSONDecodeError:
            return {"improved": response.content}
