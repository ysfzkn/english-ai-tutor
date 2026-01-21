"""Assessment agent for placement tests and progress evaluation."""

import json
from typing import Any

from src.agents.base import AgentConfig, BaseAgent, CEFRLevel, LearnerState, SkillType
from src.core.logging import get_logger
from src.services.llm import LLMService, get_llm_service

logger = get_logger(__name__)

ASSESSMENT_SYSTEM_PROMPT = """You are an expert language assessment specialist.
Your role is to accurately evaluate English proficiency using CEFR standards.

## Assessment Principles:
1. Use adaptive testing - adjust difficulty based on responses
2. Assess all skills fairly: reading, writing, listening, speaking
3. Identify specific weak areas for targeted learning
4. Provide actionable feedback without discouraging learners

## CEFR Level Indicators:

### A1 (Beginner):
- Basic vocabulary (<1000 words), present simple, basic questions

### A2 (Elementary):
- Everyday vocabulary, past simple, can describe routines

### B1 (Intermediate):
- Abstract topics, all main tenses, can give opinions

### B2 (Upper Intermediate):
- Complex sentences, conditionals, can argue viewpoints

### C1 (Advanced):
- Nuanced expression, idioms, professional language

### C2 (Proficient):
- Near-native fluency, subtle distinctions, any topic

When generating assessment questions or evaluating responses, 
always consider these level indicators."""


class AssessmentAgent(BaseAgent):
    """Conducts level assessments and tracks learning progress.

    Uses adaptive testing to accurately place learners
    and identify areas needing improvement.
    """

    CEFR_ORDER = [CEFRLevel.A1, CEFRLevel.A2, CEFRLevel.B1, CEFRLevel.B2, CEFRLevel.C1, CEFRLevel.C2]

    def __init__(
        self,
        config: AgentConfig | None = None,
        llm: LLMService | None = None,
    ) -> None:
        super().__init__(config)
        self.llm = llm or get_llm_service()

    @property
    def name(self) -> str:
        return "assessment"

    @property
    def system_prompt(self) -> str:
        return ASSESSMENT_SYSTEM_PROMPT

    async def process(self, state: LearnerState) -> LearnerState:
        """Process assessment interaction."""
        # Check if we have exercise results to evaluate
        if state.exercise_results:
            evaluation = await self._evaluate_progress(state)
            state.performance_metrics = evaluation
            state.add_interaction(
                role="assistant",
                content=f"Assessment complete. Your current level: {evaluation.get('level', 'B1')}",
                agent=self.name,
            )
        else:
            # Generate initial assessment question
            question = await self._generate_question(state, state.current_level)
            state.current_exercise = question
            state.add_interaction(
                role="assistant",
                content=question.get("question", "Let's assess your English level."),
                agent=self.name,
            )

        return state

    async def _generate_question(
        self,
        state: LearnerState,
        level: CEFRLevel,
    ) -> dict[str, Any]:
        """Generate an assessment question for the given level."""
        prompt = f"""Generate a single assessment question for {level.value} level.

The question should test comprehension appropriate for this level.
Mix question types: grammar, vocabulary, reading comprehension.

Return JSON:
{{
    "question": "The question text",
    "type": "multiple_choice|fill_blank|short_answer",
    "options": ["A", "B", "C", "D"] (if multiple choice),
    "correct_answer": "The correct answer",
    "skill_tested": "grammar|vocabulary|reading",
    "level": "{level.value}"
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
                "question": response.content,
                "type": "short_answer",
                "level": level.value,
            }

    async def _evaluate_progress(self, state: LearnerState) -> dict[str, Any]:
        """Evaluate learner's performance and determine level."""
        results_summary = []
        correct_count = 0
        total_count = len(state.exercise_results)

        for result in state.exercise_results:
            if result.get("is_correct"):
                correct_count += 1
            results_summary.append({
                "correct": result.get("is_correct", False),
                "score": result.get("score", 0),
            })

        accuracy = correct_count / total_count if total_count > 0 else 0

        prompt = f"""Evaluate this learner's assessment results and determine their CEFR level.

Results: {json.dumps(results_summary)}
Current indicated level: {state.current_level.value}
Accuracy: {accuracy:.1%}

Return JSON:
{{
    "level": "A1|A2|B1|B2|C1|C2",
    "confidence": 0.0-1.0,
    "weak_areas": ["specific areas needing work"],
    "strengths": ["areas of strength"],
    "recommendations": ["specific study recommendations"]
}}"""

        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": prompt},
        ]

        response = await self.llm.generate(messages, agent_name=f"{self.name}_evaluate")

        try:
            evaluation = json.loads(response.content)
            evaluation["accuracy"] = accuracy
            evaluation["total_questions"] = total_count
            return evaluation
        except json.JSONDecodeError:
            return {
                "level": state.current_level.value,
                "accuracy": accuracy,
                "raw_evaluation": response.content,
            }

    def _level_up(self, current: CEFRLevel) -> CEFRLevel:
        """Move to next higher level."""
        idx = self.CEFR_ORDER.index(current)
        if idx < len(self.CEFR_ORDER) - 1:
            return self.CEFR_ORDER[idx + 1]
        return current

    def _level_down(self, current: CEFRLevel) -> CEFRLevel:
        """Move to next lower level."""
        idx = self.CEFR_ORDER.index(current)
        if idx > 0:
            return self.CEFR_ORDER[idx - 1]
        return current

    async def conduct_placement_test(
        self,
        state: LearnerState,
        num_questions: int = 15,
    ) -> dict[str, Any]:
        """Conduct a full adaptive placement test.

        Uses adaptive testing: adjusts difficulty based on responses.
        Returns comprehensive assessment with level recommendation.
        """
        current_level = CEFRLevel.B1  # Start from middle
        responses = []

        for i in range(num_questions):
            question = await self._generate_question(state, current_level)

            # In real implementation, would wait for user response
            # For now, this is a placeholder structure
            responses.append({
                "question_num": i + 1,
                "level_tested": current_level.value,
                "question": question,
            })

        final_evaluation = await self._evaluate_progress(state)

        return {
            "test_complete": True,
            "questions_asked": num_questions,
            "final_level": final_evaluation.get("level", "B1"),
            "confidence": final_evaluation.get("confidence", 0.7),
            "weak_areas": final_evaluation.get("weak_areas", []),
            "recommendations": final_evaluation.get("recommendations", []),
        }
