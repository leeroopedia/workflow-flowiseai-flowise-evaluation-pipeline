"""
Low-level HTTP client for communicating with a Flowise instance.

Wraps all REST calls used by the evaluation pipeline:
datasets, evaluators, evaluations, chatflows, and predictions.
"""

import logging
from typing import Any, Dict, List, Optional

import requests

logger = logging.getLogger(__name__)


class FlowiseClient:
    """Thin wrapper around the Flowise REST API.

    Args:
        base_url: Root URL of the Flowise server (e.g. ``http://localhost:3000``).
        api_key: Optional Bearer token for authenticated access.
        timeout: Request timeout in seconds.
    """

    def __init__(self, base_url: str, api_key: str = "", timeout: int = 120) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        if api_key:
            self.session.headers["Authorization"] = f"Bearer {api_key}"
        self.session.headers["Content-Type"] = "application/json"

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _url(self, path: str) -> str:
        return f"{self.base_url}/api/v1{path}"

    def _get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Any:
        resp = self.session.get(self._url(path), params=params, timeout=self.timeout)
        resp.raise_for_status()
        return resp.json()

    def _post(self, path: str, json: Optional[Dict[str, Any]] = None) -> Any:
        resp = self.session.post(self._url(path), json=json, timeout=self.timeout)
        resp.raise_for_status()
        return resp.json()

    def _put(self, path: str, json: Optional[Dict[str, Any]] = None) -> Any:
        resp = self.session.put(self._url(path), json=json, timeout=self.timeout)
        resp.raise_for_status()
        return resp.json()

    def _delete(self, path: str) -> Any:
        resp = self.session.delete(self._url(path), timeout=self.timeout)
        resp.raise_for_status()
        return resp.json()

    def _patch(self, path: str, json: Optional[Dict[str, Any]] = None) -> Any:
        resp = self.session.patch(self._url(path), json=json, timeout=self.timeout)
        resp.raise_for_status()
        return resp.json()

    # ------------------------------------------------------------------
    # Datasets
    # ------------------------------------------------------------------

    def get_all_datasets(self, params: Optional[Dict[str, Any]] = None) -> Any:
        """GET /datasets"""
        return self._get("/datasets", params=params)

    def get_dataset(self, dataset_id: str, params: Optional[Dict[str, Any]] = None) -> Any:
        """GET /datasets/set/{id}"""
        return self._get(f"/datasets/set/{dataset_id}", params=params)

    def create_dataset(self, name: str, description: str = "") -> Any:
        """POST /datasets/set"""
        return self._post("/datasets/set", json={"name": name, "description": description})

    def update_dataset(self, dataset_id: str, body: Dict[str, Any]) -> Any:
        """PUT /datasets/set/{id}"""
        return self._put(f"/datasets/set/{dataset_id}", json=body)

    def delete_dataset(self, dataset_id: str) -> Any:
        """DELETE /datasets/set/{id}"""
        return self._delete(f"/datasets/set/{dataset_id}")

    # ------------------------------------------------------------------
    # Dataset rows
    # ------------------------------------------------------------------

    def create_dataset_row(self, dataset_id: str, input_text: str, expected_output: str) -> Any:
        """POST /datasets/rows"""
        return self._post(
            "/datasets/rows",
            json={"datasetId": dataset_id, "input": input_text, "expectedOutput": expected_output},
        )

    def update_dataset_row(self, row_id: str, body: Dict[str, Any]) -> Any:
        """PUT /datasets/rows/{id}"""
        return self._put(f"/datasets/rows/{row_id}", json=body)

    def delete_dataset_row(self, row_id: str) -> Any:
        """DELETE /datasets/rows/{id}"""
        return self._delete(f"/datasets/rows/{row_id}")

    def delete_dataset_rows(self, ids: List[str]) -> Any:
        """PATCH /datasets/rows  (bulk delete)"""
        return self._patch("/datasets/rows", json={"ids": ids})

    # ------------------------------------------------------------------
    # Evaluators
    # ------------------------------------------------------------------

    def get_all_evaluators(self, params: Optional[Dict[str, Any]] = None) -> Any:
        """GET /evaluators"""
        return self._get("/evaluators", params=params)

    def get_evaluator(self, evaluator_id: str) -> Any:
        """GET /evaluators/{id}"""
        return self._get(f"/evaluators/{evaluator_id}")

    def create_evaluator(self, body: Dict[str, Any]) -> Any:
        """POST /evaluators"""
        return self._post("/evaluators", json=body)

    def update_evaluator(self, evaluator_id: str, body: Dict[str, Any]) -> Any:
        """PUT /evaluators/{id}"""
        return self._put(f"/evaluators/{evaluator_id}", json=body)

    def delete_evaluator(self, evaluator_id: str) -> Any:
        """DELETE /evaluators/{id}"""
        return self._delete(f"/evaluators/{evaluator_id}")

    # ------------------------------------------------------------------
    # Evaluations
    # ------------------------------------------------------------------

    def get_all_evaluations(self, params: Optional[Dict[str, Any]] = None) -> Any:
        """GET /evaluations"""
        return self._get("/evaluations", params=params)

    def get_evaluation(self, evaluation_id: str) -> Any:
        """GET /evaluations/{id}"""
        return self._get(f"/evaluations/{evaluation_id}")

    def create_evaluation(self, body: Dict[str, Any]) -> Any:
        """POST /evaluations"""
        return self._post("/evaluations", json=body)

    def delete_evaluation(self, evaluation_id: str) -> Any:
        """DELETE /evaluations/{id}"""
        return self._delete(f"/evaluations/{evaluation_id}")

    def run_again(self, evaluation_id: str) -> Any:
        """POST /evaluations/run-again/{id}"""
        return self._post(f"/evaluations/run-again/{evaluation_id}")

    def get_versions(self, evaluation_id: str) -> Any:
        """GET /evaluations/versions/{id}"""
        return self._get(f"/evaluations/versions/{evaluation_id}")

    def is_outdated(self, evaluation_id: str) -> Any:
        """GET /evaluations/is-outdated/{id}"""
        return self._get(f"/evaluations/is-outdated/{evaluation_id}")

    def delete_evaluations(self, ids: List[str], delete_all_versions: bool = False) -> Any:
        """PATCH /evaluations  (bulk delete)"""
        return self._patch("/evaluations", json={"ids": ids, "isDeleteAllVersion": delete_all_versions})

    # ------------------------------------------------------------------
    # Chatflows (for listing available flows)
    # ------------------------------------------------------------------

    def get_all_chatflows(self, params: Optional[Dict[str, Any]] = None) -> Any:
        """GET /chatflows"""
        return self._get("/chatflows", params=params)

    def get_all_agentflows(self, flow_type: str = "AGENTFLOW", params: Optional[Dict[str, Any]] = None) -> Any:
        """GET /chatflows?type={flow_type}"""
        p = dict(params or {})
        p["type"] = flow_type
        return self._get("/chatflows", params=p)

    # ------------------------------------------------------------------
    # Predictions (used internally by evaluation runs)
    # ------------------------------------------------------------------

    def send_prediction(self, chatflow_id: str, question: str, chat_id: str = "") -> Any:
        """POST /prediction/{chatflowId}"""
        body: Dict[str, Any] = {"question": question}
        if chat_id:
            body["chatId"] = chat_id
        return self._post(f"/prediction/{chatflow_id}", json=body)
