from typing import Dict, Any
import json
import re

from agno.agent import Agent
from agno.models.openai import OpenAIChat

from settings import get_settings


settings = get_settings()


class QualificationAgent:
    """
    Agno-based agent for lead qualification.

    Responsibilities:
    - Infer intent score (0–1)
    - Check location fit
    - Normalize preferred time
    - Return STRICT JSON
    """

    def __init__(self):
        self.agent = Agent(
            name="lead_qualification_agent",
            model=OpenAIChat(
                api_key=settings.llm_api_key,
                temperature=0.2,
            ),
            instructions=self._system_prompt(),
        )

    def _system_prompt(self) -> str:
        return """
You are a lead qualification assistant for a fitness business.

Your task:
Analyze the lead information and return ONLY a valid JSON object.

Rules:
- No explanations
- No markdown
- No extra text
- No comments
- Output must be valid JSON ONLY

JSON schema:
{
  "intent_score": number,          // 0.0 to 1.0
  "location_fit": boolean,
  "preferred_time_windows": string[],
  "qualification_notes": string
}
"""

    def qualify(self, lead_payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run qualification reasoning.

        Input: dict of lead attributes
        Output: validated dict with intent_score and location_fit
        """

        # ----------------------------
        # Convert input → natural text
        # ----------------------------
        user_prompt = (
            f"Lead details:\n"
            f"Name: {lead_payload.get('name', 'N/A')}\n"
            f"Location: {lead_payload.get('location', 'N/A')}\n"
            f"Fitness Goal: {lead_payload.get('fitness_goal', 'N/A')}\n"
            f"Preferred Time: {lead_payload.get('preferred_time', 'N/A')}\n"
            f"Source: {lead_payload.get('source', 'N/A')}\n"
        )

        # ----------------------------
        # Run agent
        # ----------------------------
        run = self.agent.run(user_prompt)

        # 1️⃣ Extract text safely
        text = None

        if hasattr(run, "output") and run.output:
            text = run.output

        elif hasattr(run, "response") and run.response:
            text = run.response

        elif hasattr(run, "messages") and run.messages:
            text = run.messages[-1].content

        if not text:
            raise RuntimeError("Agent produced no text output")

        # 2️⃣ Extract JSON from text (VERY IMPORTANT)
        match = re.search(r"\{.*\}", text, re.DOTALL)

        if not match:
            raise RuntimeError(f"Agent output not JSON:\n{text}")

        try:
            data = json.loads(match.group())
        except json.JSONDecodeError as e:
            raise RuntimeError(f"Invalid JSON from agent:\n{text}") from e

        # 3️⃣ Validate minimal contract
        required = {"intent_score", "location_fit"}
        if not required.issubset(data):
            raise RuntimeError(f"Missing required fields in agent output: {data}")

        return data
