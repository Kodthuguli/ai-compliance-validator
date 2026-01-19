from tools.llm_client import GroqLLMClient
from logs.logger import get_logger


class JudgeAgent:
    """
    Judge Agent
    -----------
    Evaluates the reasoning produced by the primary LLM.
    """

    def __init__(self):
        self.llm = GroqLLMClient(model_name="llama-3.1-8b-instant")
        self.logger = get_logger("JudgeAgent")

    def evaluate(
        self,
        violations: list,
        llm_reasoning: str,
        llm_confidence: float
    ) -> dict:
        """
        Evaluates LLM reasoning quality and alignment with violations.
        """

        system_prompt = (
            "You are a compliance AI auditor assistant. "
            "Evaluate whether the reasoning aligns with the violations and dont do assumption."
        )

        user_prompt = f"""
Violations:
{violations}

LLM Reasoning:
{llm_reasoning}

LLM Confidence:
{llm_confidence}

Tasks:
1. Is the reasoning logically sound?
2. Does it align with the violations?
3. Is the confidence justified?

Respond in JSON with:
- verdict (ACCEPTABLE / WEAK / INCORRECT)
- suggested_confidence (0 to 1)
- comments
"""

        response = self.llm.generate(system_prompt, user_prompt)

        self.logger.info(
            f"Judge evaluation completed | Verdict response received"
        )

        return response
