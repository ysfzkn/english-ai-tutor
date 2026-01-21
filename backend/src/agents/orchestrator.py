"""Orchestrator agent for routing learning requests to appropriate agents."""

from typing import Literal

from langgraph.graph import END, StateGraph

from src.agents.base import AgentConfig, BaseAgent, LearnerState, SkillType
from src.core.logging import get_logger
from src.services.llm import LLMService, get_llm_service

logger = get_logger(__name__)

ORCHESTRATOR_SYSTEM_PROMPT = """You are an intelligent learning orchestrator for an English language learning platform.

Your role is to:
1. Analyze the learner's intent and current state
2. Determine the most appropriate learning path
3. Route to the correct specialized agent

Based on the learner's message and profile, respond with a JSON object:
{
    "intent": "practice|assessment|planning|question|conversation",
    "skill": "speaking|writing|reading|listening|grammar|vocabulary|general",
    "action": "Continue current exercise|Start new exercise|Provide explanation|Generate feedback",
    "confidence": 0.0-1.0
}

Consider:
- Current skill level: {level}
- Target exam: {target_exam}
- Weak areas: {weak_areas}
- Current module: {module}

Always prioritize the learner's explicit requests while gently guiding them towards their goals."""


RouteType = Literal["tutor", "assessment", "planner", "speaking", "writing", "end"]


class OrchestratorAgent(BaseAgent):
    """Routes learner requests to appropriate specialized agents.

    Uses intent classification to determine optimal learning path
    and maintains session continuity across interactions.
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
        return "orchestrator"

    @property
    def system_prompt(self) -> str:
        return ORCHESTRATOR_SYSTEM_PROMPT

    async def process(self, state: LearnerState) -> LearnerState:
        """Analyze intent and determine routing."""
        if not state.interaction_history:
            state.next_action = "tutor"
            return state

        # Get last user message
        user_messages = [
            m for m in state.interaction_history
            if m.get("role") == "user"
        ]

        if not user_messages:
            state.next_action = "tutor"
            return state

        last_message = user_messages[-1]["content"]

        # Build context-aware prompt
        prompt = self.system_prompt.format(
            level=state.current_level.value,
            target_exam=state.target_exam or "general",
            weak_areas=", ".join(state.weak_areas) or "none identified",
            module=state.current_module or "general",
        )

        messages = [
            {"role": "system", "content": prompt},
            {"role": "user", "content": f"Learner message: {last_message}"},
        ]

        response = await self.llm.generate(messages, agent_name=self.name)
        routing = self._parse_routing(response.content)

        state.next_action = routing
        logger.info(
            "Orchestrator routing",
            session_id=str(state.session_id),
            route=routing,
        )

        return state

    def _parse_routing(self, response: str) -> str:
        """Parse LLM response to determine route."""
        response_lower = response.lower()

        if "speaking" in response_lower:
            return "speaking"
        elif "writing" in response_lower:
            return "writing"
        elif "assessment" in response_lower:
            return "assessment"
        elif "planning" in response_lower or "plan" in response_lower:
            return "planner"
        else:
            return "tutor"

    def select_route(self, state: LearnerState) -> RouteType:
        """Determine next node based on state."""
        action = state.next_action

        if action == "speaking":
            return "speaking"
        elif action == "writing":
            return "writing"
        elif action == "assessment":
            return "assessment"
        elif action == "planner":
            return "planner"
        elif state.error:
            return "end"
        else:
            return "tutor"


def create_orchestrator_graph(orchestrator: OrchestratorAgent) -> StateGraph:
    """Create LangGraph workflow with orchestrator routing.

    The graph structure:
    - Entry: orchestrator analyzes intent
    - Conditional routing to specialized agents
    - All agents return to orchestrator for next action
    - End when session complete or error
    """
    from src.agents.assessment import AssessmentAgent
    from src.agents.tutor import TutorAgent

    # Initialize agents
    tutor = TutorAgent()
    assessment = AssessmentAgent()

    # Build graph
    workflow = StateGraph(LearnerState)

    # Add nodes
    workflow.add_node("orchestrator", orchestrator.process)
    workflow.add_node("tutor", tutor.process)
    workflow.add_node("assessment", assessment.process)

    # Add conditional routing from orchestrator
    workflow.add_conditional_edges(
        "orchestrator",
        orchestrator.select_route,
        {
            "tutor": "tutor",
            "assessment": "assessment",
            "speaking": "tutor",  # Handled by tutor for now
            "writing": "tutor",
            "planner": "tutor",
            "end": END,
        },
    )

    # Route back to orchestrator after processing
    workflow.add_edge("tutor", "orchestrator")
    workflow.add_edge("assessment", END)

    workflow.set_entry_point("orchestrator")

    return workflow.compile()
