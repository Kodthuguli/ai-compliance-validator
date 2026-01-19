import os
import time
from groq import Groq

from logs.logger import get_logger


class GroqLLMClient:
    """
    Generic Groq LLM client with cost & token logging.
    """

    # Approximate Groq pricing (USD / 1M tokens)
    MODEL_PRICING = {
        "llama-3.1-8b-instant": 0.05,
    }

    def __init__(self, model_name: str):
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.model_name = model_name
        self.logger = get_logger("GroqLLMClient")

    def generate(self, system_prompt: str, user_prompt: str) -> dict:
        """
        Calls Groq LLM and returns response, tokens, latency, cost.
        """

        start_time = time.time()

        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.2
        )

        duration_ms = int((time.time() - start_time) * 1000)

        content = response.choices[0].message.content
        usage = response.usage

        total_tokens = usage.total_tokens
        cost = self._calculate_cost(total_tokens)

        self.logger.info(
            f"LLM Call | Model={self.model_name} | "
            f"Tokens={total_tokens} | "
            f"Cost=${cost:.6f} | "
            f"Time={duration_ms}ms"
        )

        return {
            "content": content,
            "tokens": total_tokens,
            "cost": cost,
            "latency_ms": duration_ms
        }

    def _calculate_cost(self, tokens: int) -> float:
        price_per_million = self.MODEL_PRICING.get(self.model_name, 0)
        return (tokens / 1_000_000) * price_per_million
