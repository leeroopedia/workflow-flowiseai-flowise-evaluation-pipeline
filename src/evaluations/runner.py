"""
Evaluation run management for the Flowise evaluation pipeline.

Orchestrates creating evaluation runs, fetching results, re-running
evaluations, and comparing versions.
"""

import json
import logging
from typing import Any, Dict, List, Optional

from src.client.flowise_client import FlowiseClient

logger = logging.getLogger(__name__)


class EvaluationRunner:
    """Create, execute, and inspect evaluation runs on a Flowise instance.

    Args:
        client: An authenticated :class:`FlowiseClient`.
    """

    def __init__(self, client: FlowiseClient) -> None:
        self.client = client

    def list_evaluations(self) -> List[Dict[str, Any]]:
        """Return all evaluation runs."""
        data = self.client.get_all_evaluations()
        logger.info("Found %d evaluation(s)", len(data) if isinstance(data, list) else 0)
        return data if isinstance(data, list) else []

    def create_evaluation(
        self,
        name: str,
        dataset_id: str,
        chatflow_ids: List[str],
        chatflow_names: List[str],
        chatflow_types: Optional[List[str]] = None,
        simple_evaluator_ids: Optional[List[str]] = None,
        llm_evaluator_ids: Optional[List[str]] = None,
        llm: str = "",
        model: str = "",
        credential_id: str = "",
        dataset_as_one_conversation: bool = False,
    ) -> Any:
        """Create and start an evaluation run.

        Args:
            name: Friendly name for this evaluation run.
            dataset_id: ID of the dataset to evaluate against.
            chatflow_ids: One or more chatflow/agentflow IDs to evaluate.
            chatflow_names: Display names matching ``chatflow_ids``.
            chatflow_types: Flow type per ID (``"Chatflow"``, ``"Agentflow v2"``, etc.).
            simple_evaluator_ids: IDs of text/numeric/JSON evaluators to apply.
            llm_evaluator_ids: IDs of LLM-based evaluators to apply.
            llm: LLM node name for grading (e.g. ``"chatOpenAI"``).
            model: Model identifier (e.g. ``"gpt-4"``).
            credential_id: Flowise credential ID for the grading LLM.
            dataset_as_one_conversation: Treat all rows as a single conversation.

        Returns:
            The created evaluation run(s) from the server.
        """
        evaluation_type = "llm" if credential_id else "benchmarking"

        body: Dict[str, Any] = {
            "name": name,
            "evaluationType": evaluation_type,
            "datasetId": dataset_id,
            "chatflowId": json.dumps(chatflow_ids),
            "chatflowName": json.dumps(chatflow_names),
            "chatflowType": json.dumps(chatflow_types or ["Chatflow"] * len(chatflow_ids)),
            "selectedSimpleEvaluators": simple_evaluator_ids or [],
            "selectedLLMEvaluators": llm_evaluator_ids or [],
            "datasetAsOneConversation": dataset_as_one_conversation,
        }

        if credential_id:
            body["credentialId"] = credential_id
        if llm:
            body["llm"] = llm
        if model:
            body["model"] = model

        logger.info(
            "Creating evaluation '%s' (type=%s, dataset=%s, flows=%s)",
            name,
            evaluation_type,
            dataset_id,
            chatflow_ids,
        )
        result = self.client.create_evaluation(body)
        logger.info("Evaluation created successfully")
        return result

    def get_results(self, evaluation_id: str) -> Dict[str, Any]:
        """Fetch full evaluation results including per-row data.

        Args:
            evaluation_id: The evaluation run ID.

        Returns:
            Evaluation object with ``rows``, ``average_metrics``, chart data, etc.
        """
        data = self.client.get_evaluation(evaluation_id)
        logger.info("Retrieved evaluation results for %s", evaluation_id)
        return data

    def run_again(self, evaluation_id: str) -> Any:
        """Re-run an existing evaluation to create a new version.

        Args:
            evaluation_id: The evaluation to re-run.

        Returns:
            Server response.
        """
        logger.info("Re-running evaluation %s", evaluation_id)
        return self.client.run_again(evaluation_id)

    def get_versions(self, evaluation_id: str) -> List[Dict[str, Any]]:
        """Get version history for an evaluation.

        Args:
            evaluation_id: The evaluation to query.

        Returns:
            List of version objects with ``id``, ``version``, ``runDate``.
        """
        data = self.client.get_versions(evaluation_id)
        versions = data.get("versions", []) if isinstance(data, dict) else []
        logger.info("Found %d version(s) for evaluation %s", len(versions), evaluation_id)
        return versions

    def check_outdated(self, evaluation_id: str) -> Dict[str, Any]:
        """Check whether an evaluation is outdated.

        An evaluation becomes outdated when the underlying chatflow or dataset
        has been modified since the last run.

        Args:
            evaluation_id: The evaluation to check.

        Returns:
            Dict with ``isOutdated`` flag and optional detail about what changed.
        """
        data = self.client.is_outdated(evaluation_id)
        if isinstance(data, dict) and data.get("isOutdated"):
            logger.warning("Evaluation %s is outdated", evaluation_id)
        return data if isinstance(data, dict) else {}

    def delete_evaluation(self, evaluation_id: str) -> None:
        """Delete a single evaluation run."""
        self.client.delete_evaluation(evaluation_id)
        logger.info("Deleted evaluation %s", evaluation_id)

    def delete_evaluations(self, ids: List[str], delete_all_versions: bool = False) -> None:
        """Bulk-delete evaluations."""
        self.client.delete_evaluations(ids, delete_all_versions)
        logger.info("Deleted %d evaluation(s)", len(ids))
