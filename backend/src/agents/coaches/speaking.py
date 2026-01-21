"""Speaking coach for pronunciation and fluency practice."""

import json
from dataclasses import dataclass
from typing import Any

from src.agents.base import AgentConfig, BaseAgent, LearnerState
from src.core.logging import get_logger
from src.services.llm import LLMService, get_llm_service

logger = get_logger(__name__)

SPEAKING_COACH_PROMPT = """You are a speaking and pronunciation coach for English learners.

## Your Expertise:
- Phonetics and pronunciation patterns
- Common pronunciation errors for Turkish speakers
- Fluency development techniques
- Conversational English patterns

## When Analyzing Speech:
1. Identify pronunciation errors specific to Turkish speakers
2. Note fluency issues (pauses, filler words, repetitions)
3. Assess vocabulary appropriateness
4. Evaluate grammar in spoken context

## Common Turkish Speaker Challenges:
- /w/ vs /v/ distinction ("wine" vs "vine")
- /θ/ and /ð/ sounds ("think", "this")
- Word stress patterns
- Intonation in questions
- Silent letters

## Feedback Style:
- Be encouraging and specific
- Provide phonetic guidance when helpful
- Suggest practice techniques
- Compare with similar sounds in Turkish when useful"""


@dataclass
class SpeechAnalysis:
    """Result of speech analysis."""

    transcription: str
    pronunciation_score: float
    fluency_score: float
    grammar_feedback: list[str]
    vocabulary_feedback: list[str]
    overall_feedback: str
    improvement_tips: list[str]


class SpeakingCoach(BaseAgent):
    """Specialized coach for speaking and pronunciation practice.

    Analyzes spoken English and provides detailed feedback
    on pronunciation, fluency, grammar, and vocabulary.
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
        return "speaking_coach"

    @property
    def system_prompt(self) -> str:
        return SPEAKING_COACH_PROMPT

    async def process(self, state: LearnerState) -> LearnerState:
        """Process speaking practice interaction."""
        # Generate speaking prompt if no current exercise
        if not state.current_exercise:
            prompt = await self.generate_speaking_prompt(state)
            state.current_exercise = prompt
            state.add_interaction(
                role="assistant",
                content=prompt.get("prompt", "Please read the following text aloud."),
                agent=self.name,
            )
        return state

    async def generate_speaking_prompt(
        self,
        state: LearnerState,
        topic: str | None = None,
    ) -> dict[str, Any]:
        """Generate a speaking practice prompt."""
        level = state.current_level.value
        topic_text = topic or "everyday conversation"

        prompt = f"""Generate a speaking practice prompt for a {level} level learner.
Topic: {topic_text}

Create a prompt that:
1. Is appropriate for {level} level
2. Targets common pronunciation challenges for Turkish speakers
3. Can be completed in 30-60 seconds of speaking

Return JSON:
{{
    "prompt": "The speaking prompt or question",
    "expected_duration_seconds": 30-60,
    "key_vocabulary": ["important words to pronounce correctly"],
    "pronunciation_focus": ["specific sounds to practice"],
    "model_response": "An example of a good response"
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
                "prompt": response.content,
                "type": "free_speech",
            }

    async def analyze_speech(
        self,
        state: LearnerState,
        transcription: str,
        expected_text: str | None = None,
    ) -> SpeechAnalysis:
        """Analyze transcribed speech and provide feedback.

        Args:
            state: Current learner state.
            transcription: Speech-to-text transcription.
            expected_text: Expected response if scripted practice.

        Returns:
            Detailed speech analysis with scores and feedback.
        """
        level = state.current_level.value

        prompt = f"""Analyze this {level} level learner's spoken English.

Transcription: "{transcription}"
{f'Expected text: "{expected_text}"' if expected_text else ''}

Evaluate and return JSON:
{{
    "pronunciation_score": 0.0-1.0,
    "fluency_score": 0.0-1.0,
    "grammar_errors": ["list of grammar issues in speech"],
    "vocabulary_level": "appropriate|too_simple|too_advanced",
    "filler_words": ["um", "uh", etc. if present],
    "overall_feedback": "Encouraging summary of performance",
    "specific_improvements": [
        {{"sound": "/θ/", "word": "think", "tip": "Practice tip"}}
    ],
    "strengths": ["What the learner did well"]
}}"""

        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": prompt},
        ]

        response = await self.llm.generate(messages, agent_name=f"{self.name}_analyze")

        try:
            data = json.loads(response.content)
            return SpeechAnalysis(
                transcription=transcription,
                pronunciation_score=data.get("pronunciation_score", 0.7),
                fluency_score=data.get("fluency_score", 0.7),
                grammar_feedback=data.get("grammar_errors", []),
                vocabulary_feedback=[data.get("vocabulary_level", "appropriate")],
                overall_feedback=data.get("overall_feedback", "Good effort!"),
                improvement_tips=data.get("specific_improvements", []),
            )
        except json.JSONDecodeError:
            return SpeechAnalysis(
                transcription=transcription,
                pronunciation_score=0.7,
                fluency_score=0.7,
                grammar_feedback=[],
                vocabulary_feedback=[],
                overall_feedback=response.content,
                improvement_tips=[],
            )

    async def generate_pronunciation_drill(
        self,
        target_sound: str,
        level: str = "B1",
    ) -> dict[str, Any]:
        """Generate a pronunciation drill for a specific sound."""
        prompt = f"""Create a pronunciation drill for the {target_sound} sound.
Target level: {level}

Include:
1. Minimal pairs (words that differ only in this sound)
2. Practice sentences
3. Tips for Turkish speakers

Return JSON:
{{
    "target_sound": "{target_sound}",
    "minimal_pairs": [["word1", "word2"], ...],
    "practice_words": ["word1", "word2", ...],
    "practice_sentences": ["sentence1", "sentence2", ...],
    "turkish_comparison": "How this sound relates to Turkish phonology",
    "production_tips": ["Step-by-step pronunciation guide"]
}}"""

        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": prompt},
        ]

        response = await self.llm.generate(messages, agent_name=f"{self.name}_drill")

        try:
            return json.loads(response.content)
        except json.JSONDecodeError:
            return {"raw_content": response.content}
