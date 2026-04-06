import json
import logging

from langchain_groq import ChatGroq

from src.config.settings import get_settings
from src.prompts.registry import PromptVersion

logger = logging.getLogger(__name__)


class PromptEvaluator:
    def __init__(self):
        settings = get_settings()
        self.llm = ChatGroq(
            model=settings.groq_model,
            temperature=0,
            api_key=settings.groq_api_key,
        )

    def evaluate(self, prompt: PromptVersion, test_cases: list[dict]) -> dict:
        results = []

        for case in test_cases:
            formatted = prompt.template.format(**case["inputs"])
            response = self.llm.invoke(formatted)
            output = response.content

            judge_prompt = f"""Evaluate this response.

Expected behavior: {case['expected']}
Actual response: {output}

Score 1-5 on: accuracy, completeness, relevance.
Return JSON: {{"accuracy": N, "completeness": N, "relevance": N, "avg": N, "notes": "..."}}"""

            judge_response = self.llm.invoke(judge_prompt)

            try:
                score = json.loads(judge_response.content)
            except json.JSONDecodeError:
                score = {"accuracy": 3, "completeness": 3, "relevance": 3, "avg": 3, "notes": "Parse error"}

            results.append({
                "case": case["name"],
                "scores": score,
                "passed": score.get("avg", 0) >= 3.5,
            })

        passed = sum(1 for r in results if r["passed"])
        return {
            "prompt": f"{prompt.name}@{prompt.version}",
            "hash": prompt.hash,
            "pass_rate": f"{passed}/{len(results)}",
            "avg_score": round(
                sum(r["scores"].get("avg", 0) for r in results) / len(results), 2
            ),
            "details": results,
        }

    def ab_test(
        self,
        prompt_a: PromptVersion,
        prompt_b: PromptVersion,
        test_cases: list[dict],
    ) -> dict:
        results_a = self.evaluate(prompt_a, test_cases)
        results_b = self.evaluate(prompt_b, test_cases)

        winner = "A" if results_a["avg_score"] >= results_b["avg_score"] else "B"

        return {
            "winner": winner,
            "prompt_a": results_a,
            "prompt_b": results_b,
            "recommendation": (
                f"Promote {prompt_a.version if winner == 'A' else prompt_b.version} "
                f"to production"
            ),
        }
