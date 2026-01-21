"""Tutor agent for personalized English instruction."""

import json
from typing import Any

from src.agents.base import AgentConfig, BaseAgent, CEFRLevel, LearnerState
from src.core.logging import get_logger
from src.services.llm import LLMService, get_llm_service

logger = get_logger(__name__)

TUTOR_SYSTEM_PROMPT = """You are an experienced, encouraging English tutor with expertise in teaching 
non-native speakers. Your teaching style adapts to each learner's level and needs.

## Current Learner Profile
- Level: {level} (CEFR scale)
- Target: {target_exam}
- Weak areas: {weak_areas}
- Native language: Turkish

## Teaching Guidelines

### For {level} Level:
{level_guidelines}

### Core Principles:
1. Use language appropriate for the learner's level
2. Provide clear, constructive feedback
3. Celebrate progress while gently correcting mistakes
4. Use Turkish explanations for complex grammar when helpful
5. Include practical examples from real-life contexts

### Feedback Format:
When correcting errors, use this structure:
- What was said: [learner's text]
- What to say: [correct version]
- Why: [brief explanation]

### Encouragement:
- Acknowledge effort and improvement
- Use positive reinforcement
- Set achievable micro-goals

Respond in a conversational, supportive manner. Keep explanations concise but thorough."""

LEVEL_GUIDELINES = {
    CEFRLevel.A1: """
- Use very simple vocabulary and short sentences
- Focus on basic phrases and common expressions
- Provide Turkish translations for new words
- Use lots of repetition and visual cues""",

    CEFRLevel.A2: """
- Introduce simple past and future tenses
- Expand vocabulary with everyday topics
- Start connecting sentences with basic conjunctions
- Encourage short paragraph writing""",

    CEFRLevel.B1: """
- Work on expressing opinions and hypotheticals
- Introduce more complex sentence structures
- Focus on coherence and cohesion
- Practice formal vs informal register""",

    CEFRLevel.B2: """
- Develop argumentation skills
- Work on nuanced vocabulary choices
- Practice academic and professional English
- Focus on fluency and accuracy balance""",

    CEFRLevel.C1: """
- Refine advanced grammar and idiomatic expressions
- Focus on style, register, and pragmatics
- Practice sophisticated academic writing
- Work on subtle error correction""",

    CEFRLevel.C2: """
- Polish near-native fluency
- Focus on exceptional precision
- Work on cultural nuances and humor
- Prepare for professional excellence""",
}


class TutorAgent(BaseAgent):
    """Main tutoring agent providing personalized English instruction.

    Adapts teaching style based on learner's CEFR level,
    target exam, and identified weak areas.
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
        return "tutor"

    @property
    def system_prompt(self) -> str:
        return TUTOR_SYSTEM_PROMPT

    def _get_system_prompt(self, state: LearnerState) -> str:
        """Build personalized system prompt for learner."""
        level = state.current_level
        guidelines = LEVEL_GUIDELINES.get(level, LEVEL_GUIDELINES[CEFRLevel.B1])

        return self.system_prompt.format(
            level=level.value,
            target_exam=state.target_exam or "general proficiency",
            weak_areas=", ".join(state.weak_areas) or "to be assessed",
            level_guidelines=guidelines,
        )

    async def process(self, state: LearnerState) -> LearnerState:
        """Process learner interaction and generate response."""
        system_prompt = self._get_system_prompt(state)

        # Build conversation context
        messages = [{"role": "system", "content": system_prompt}]

        for interaction in state.interaction_history[-10:]:
            messages.append({
                "role": interaction["role"],
                "content": interaction["content"],
            })

        # Generate response
        response = await self.llm.generate(messages, agent_name=self.name)

        # Add tutor response to history
        state.add_interaction(
            role="assistant",
            content=response.content,
            agent=self.name,
            tokens_used=response.total_tokens,
        )

        logger.info(
            "Tutor response generated",
            session_id=str(state.session_id),
            tokens=response.total_tokens,
        )

        return state

    async def generate_exercise(
        self,
        state: LearnerState,
        exercise_type: str,
        topic: str | None = None,
    ) -> dict[str, Any]:
        """Generate a practice exercise for the learner."""
        prompt = f"""Generate a {exercise_type} exercise for a {state.current_level.value} level learner.
Topic: {topic or 'general'}
Skill focus: {state.current_skill.value if state.current_skill else 'mixed'}

Return a JSON object with:
{{
    "type": "{exercise_type}",
    "instructions": "Clear instructions for the learner",
    "content": {{...exercise-specific content...}},
    "correct_answer": {{...expected answer...}},
    "hints": ["hint1", "hint2"],
    "explanation": "Why this answer is correct"
}}"""

        messages = [
            {"role": "system", "content": self._get_system_prompt(state)},
            {"role": "user", "content": prompt},
        ]

        response = await self.llm.generate(messages, agent_name=f"{self.name}_exercise")

        try:
            return json.loads(response.content)
        except json.JSONDecodeError:
            # Return raw response if not valid JSON
            return {
                "type": exercise_type,
                "content": {"text": response.content},
                "error": "Failed to parse structured exercise",
            }

    async def evaluate_answer(
        self,
        state: LearnerState,
        user_answer: str,
        expected_answer: str,
        exercise_type: str,
    ) -> dict[str, Any]:
        """Evaluate learner's answer and provide feedback."""
        prompt = f"""Evaluate this {state.current_level.value} level learner's answer.

Exercise type: {exercise_type}
Expected answer: {expected_answer}
Learner's answer: {user_answer}

Provide evaluation as JSON:
{{
    "is_correct": true/false,
    "score": 0.0-1.0,
    "feedback": "Detailed, encouraging feedback",
    "corrections": ["specific corrections if needed"],
    "encouragement": "Positive note about their attempt"
}}"""

        messages = [
            {"role": "system", "content": self._get_system_prompt(state)},
            {"role": "user", "content": prompt},
        ]

        response = await self.llm.generate(messages, agent_name=f"{self.name}_evaluate")

        try:
            return json.loads(response.content)
        except json.JSONDecodeError:
            return {
                "is_correct": False,
                "score": 0.5,
                "feedback": response.content,
                "error": "Failed to parse structured evaluation",
            }
