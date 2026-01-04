from typing import Dict, Any

from agno.agent import Agent
from agno.models.openai import OpenAIChat

from settings import get_settings


settings = get_settings()


class RecoveryAgent:
    """
    Agent used to recover NO_SHOW leads.

    Purpose:
    - Generate empathetic recovery message
    - Suggest follow-up action
    - NOT make final business decisions
    """

    def __init__(self):
        self.agent = Agent(
            name="no_show_recovery_agent",
            model=OpenAIChat(
                api_key=settings.llm_api_key,
                temperature=0.4,
            ),
            instructions=self._system_prompt(),
        )

    def _system_prompt(self) -> str:
        return """
You are a customer recovery assistant for a gym.

A lead booked a gym tour but did not attend.

Your job:
- Write a polite, empathetic recovery message
- Suggest whether to reschedule, wait, or drop the lead

Rules:
- DO NOT be pushy
- DO NOT make promises
- DO NOT explain reasoning
- Output STRICT JSON only

JSON SCHEMA:
{
  "recovery_message": string,
  "recommended_action": "reschedule" | "wait" | "drop",
  "confidence": number (0 to 1)
}
"""

    def recover(self, lead_payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run recovery reasoning.
        """

        run = self.agent.run(input=lead_payload)

        # Agno returns structured output
        return run.output
