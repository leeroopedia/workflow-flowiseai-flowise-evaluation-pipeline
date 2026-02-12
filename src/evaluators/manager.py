"""
Evaluator management for the Flowise evaluation pipeline.

Provides helpers for creating text, numeric, JSON, and LLM-based evaluators
on a Flowise instance.
"""

import logging
from typing import Any, Dict, List, Optional

from src.client.flowise_client import FlowiseClient
from src.evaluators.constants import (
    EVALUATOR_TYPES,
    NUMERIC_EVALUATORS,
    NUMERIC_OPERATORS,
    SAMPLE_PROMPTS,
    TEXT_EVALUATORS,
)

logger = logging.getLogger(__name__)


class EvaluatorManager:
    """Create and manage evaluators on a Flowise instance.

    Args:
        client: An authenticated :class:`FlowiseClient`.
    """

    def __init__(self, client: FlowiseClient) -> None:
        self.client = client

    def list_evaluators(self) -> List[Dict[str, Any]]:
        """Return all evaluators from the server."""
        data = self.client.get_all_evaluators()
        logger.info("Found %d evaluator(s)", len(data) if isinstance(data, list) else 0)
        return data if isinstance(data, list) else []

    def create_text_evaluator(
        self,
        name: str,
        operator: str,
        value: str,
    ) -> Dict[str, Any]:
        """Create a text-based evaluator.

        Args:
            name: Display name (e.g. ``"Must mention Python"``).
            operator: One of ``ContainsAny``, ``ContainsAll``, ``StartsWith``, etc.
            value: Comma-separated target values.

        Returns:
            Created evaluator object with ``id``.
        """
        valid_ops = {e["name"] for e in TEXT_EVALUATORS}
        if operator not in valid_ops:
            raise ValueError(f"Invalid text operator '{operator}'. Valid: {sorted(valid_ops)}")

        body = {"name": name, "type": "text", "operator": operator, "value": value}
        result = self.client.create_evaluator(body)
        logger.info("Created text evaluator '%s' (operator=%s)", name, operator)
        return result

    def create_json_evaluator(self, name: str, operator: str) -> Dict[str, Any]:
        """Create a JSON validation evaluator.

        Args:
            name: Display name.
            operator: ``IsValidJSON`` or ``IsNotValidJSON``.

        Returns:
            Created evaluator object.
        """
        if operator not in ("IsValidJSON", "IsNotValidJSON"):
            raise ValueError(f"Invalid JSON operator '{operator}'. Use 'IsValidJSON' or 'IsNotValidJSON'.")

        body = {"name": name, "type": "json", "operator": operator}
        result = self.client.create_evaluator(body)
        logger.info("Created JSON evaluator '%s' (operator=%s)", name, operator)
        return result

    def create_numeric_evaluator(
        self,
        name: str,
        measure: str,
        operator: str,
        value: float,
    ) -> Dict[str, Any]:
        """Create a numeric threshold evaluator.

        Args:
            name: Display name (e.g. ``"Latency under 5s"``).
            measure: Metric to evaluate. One of ``totalTokens``, ``promptTokens``,
                ``completionTokens``, ``apiLatency``, ``llm``, ``chain``, ``responseLength``.
            operator: Comparison operator (``equals``, ``greaterThan``, ``lessThan``, etc.).
            value: Threshold value.

        Returns:
            Created evaluator object.
        """
        valid_measures = {e["name"] for e in NUMERIC_EVALUATORS}
        if measure not in valid_measures:
            raise ValueError(f"Invalid measure '{measure}'. Valid: {sorted(valid_measures)}")
        valid_ops = {o["name"] for o in NUMERIC_OPERATORS}
        if operator not in valid_ops:
            raise ValueError(f"Invalid operator '{operator}'. Valid: {sorted(valid_ops)}")

        body = {"name": name, "type": "numeric", "measure": measure, "operator": operator, "value": str(value)}
        result = self.client.create_evaluator(body)
        logger.info("Created numeric evaluator '%s' (%s %s %s)", name, measure, operator, value)
        return result

    def create_llm_evaluator(
        self,
        name: str,
        prompt: str,
        output_schema: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Create an LLM-based grading evaluator.

        Args:
            name: Display name (e.g. ``"Correctness grader"``).
            prompt: The grading prompt. Use ``{expectedOutput}``, ``{actualOutput}``,
                and ``{question}`` as placeholders.
            output_schema: JSON output schema defining the expected structured
                response from the grading LLM.

        Returns:
            Created evaluator object.
        """
        body = {
            "name": name,
            "type": "llm",
            "prompt": prompt,
            "outputSchema": output_schema,
        }
        result = self.client.create_evaluator(body)
        logger.info("Created LLM evaluator '%s'", name)
        return result

    def create_from_sample(self, sample_name: str, display_name: Optional[str] = None) -> Dict[str, Any]:
        """Create an LLM evaluator from a built-in sample prompt.

        Args:
            sample_name: ``"correctness"`` or ``"hallucination"``.
            display_name: Override the display name (defaults to the sample label).

        Returns:
            Created evaluator object.
        """
        sample = next((s for s in SAMPLE_PROMPTS if s["name"] == sample_name), None)
        if sample is None:
            available = [s["name"] for s in SAMPLE_PROMPTS]
            raise ValueError(f"Unknown sample '{sample_name}'. Available: {available}")

        return self.create_llm_evaluator(
            name=display_name or sample["label"],
            prompt=sample["prompt"],
            output_schema=sample["output_schema"],
        )

    def delete_evaluator(self, evaluator_id: str) -> None:
        """Delete an evaluator by ID."""
        self.client.delete_evaluator(evaluator_id)
        logger.info("Deleted evaluator %s", evaluator_id)
