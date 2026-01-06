import os
import google.generativeai as genai
from app.prompts.loader import load_prompt


class SummaryEvaluator:
    """
    Evaluates summary quality using:
    - Compression metrics
    - Conciseness
    - Tone adherence (LLM-based)
    - Factual consistency (LLM-based)
    """

    def __init__(self, model_name: str = "gemini-1.5-flash"):
        genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
        self.model = genai.GenerativeModel(model_name)

    def evaluate(
        self,
        langfuse_client,
        trace_id: str,
        original_text: str,
        summary: str,
        tone: str
    ) -> dict:
        """Run all evaluations and log scores to Langfuse"""

        # 1. Compression
        length_ratio = len(summary) / max(len(original_text), 1)
        word_count = len(summary.split())

        langfuse_client.create_score(
            trace_id=trace_id,
            name="compression_ratio",
            value=round(length_ratio, 3),
            comment=f"Summary is {round(length_ratio * 100, 1)}% of original length"
        )

        langfuse_client.create_score(
            trace_id=trace_id,
            name="word_count",
            value=word_count,
            comment=f"Summary contains {word_count} words"
        )

        # 2. Conciseness
        conciseness = min(1.0, 700 / max(word_count, 1))
        langfuse_client.create_score(
            trace_id=trace_id,
            name="conciseness",
            value=round(conciseness, 2),
            comment="1.0 = ideal length (≤700 words)"
        )

        # 3. Tone adherence
        tone_score = self._evaluate_tone(summary, tone)
        langfuse_client.create_score(
            trace_id=trace_id,
            name="tone_adherence",
            value=tone_score,
            comment=f"How well summary matches {tone} tone (0-1)"
        )

        # 4. Factual consistency
        consistency_score = self._evaluate_factual_consistency(original_text, summary)
        langfuse_client.create_score(
            trace_id=trace_id,
            name="factual_consistency",
            value=consistency_score,
            comment="Does summary accurately reflect original content? (0-1)"
        )

        return {
            "compression_ratio": length_ratio,
            "word_count": word_count,
            "conciseness": conciseness,
            "tone_adherence": tone_score,
            "factual_consistency": consistency_score,
        }

    def _evaluate_tone(self, summary: str, tone: str) -> float:
        prompt_template = load_prompt("tone_adherence", file="evaluation_prompts")
        tone_descriptions = load_prompt("tone_descriptions", file="evaluation_prompts")

        prompt = prompt_template.format(
            tone_description=tone_descriptions.get(tone, tone),
            summary=summary
        )

        try:
            response = self.model.generate_content(prompt)
            return float(response.text.strip())
        except Exception:
            return 0.5

    def _evaluate_factual_consistency(self, original: str, summary: str) -> float:
        prompt_template = load_prompt("factual_consistency", file="evaluation_prompts")

        prompt = prompt_template.format(
            original_text=original,
            summary=summary
        )

        try:
            response = self.model.generate_content(prompt)
            return float(response.text.strip())
        except Exception:
            return 0.5
