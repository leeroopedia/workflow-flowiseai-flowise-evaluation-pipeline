"""
Dataset management for the Flowise evaluation pipeline.

Handles creating datasets, adding rows individually or from CSV,
and listing/inspecting existing datasets.
"""

import csv
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.client.flowise_client import FlowiseClient

logger = logging.getLogger(__name__)


class DatasetManager:
    """Create and manage evaluation datasets on a Flowise instance.

    Args:
        client: An authenticated :class:`FlowiseClient`.
    """

    def __init__(self, client: FlowiseClient) -> None:
        self.client = client

    def list_datasets(self) -> List[Dict[str, Any]]:
        """Return all datasets from the Flowise server."""
        data = self.client.get_all_datasets()
        logger.info("Found %d dataset(s)", len(data) if isinstance(data, list) else 0)
        return data if isinstance(data, list) else []

    def create_dataset(self, name: str, description: str = "") -> Dict[str, Any]:
        """Create a new empty dataset.

        Args:
            name: Display name for the dataset.
            description: Optional human-readable description.

        Returns:
            The created dataset object including its ``id``.
        """
        result = self.client.create_dataset(name, description)
        logger.info("Created dataset '%s' with id=%s", name, result.get("id", "?"))
        return result

    def add_row(self, dataset_id: str, input_text: str, expected_output: str) -> Dict[str, Any]:
        """Add a single input/output row to a dataset.

        Args:
            dataset_id: Target dataset ID.
            input_text: The question or prompt to send to the chatflow.
            expected_output: The gold-standard expected response.

        Returns:
            The created row object.
        """
        result = self.client.create_dataset_row(dataset_id, input_text, expected_output)
        logger.debug("Added row to dataset %s", dataset_id)
        return result

    def import_csv(
        self,
        dataset_id: str,
        csv_path: str,
        input_column: str = "input",
        output_column: str = "expected_output",
    ) -> int:
        """Bulk-import rows from a CSV file.

        Args:
            dataset_id: Target dataset ID.
            csv_path: Path to a CSV file.
            input_column: Column name for the input/question field.
            output_column: Column name for the expected output field.

        Returns:
            Number of rows imported.
        """
        path = Path(csv_path)
        if not path.exists():
            raise FileNotFoundError(f"CSV file not found: {csv_path}")

        count = 0
        with open(path, newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            if input_column not in (reader.fieldnames or []):
                raise ValueError(f"CSV missing required column '{input_column}'. Found: {reader.fieldnames}")
            if output_column not in (reader.fieldnames or []):
                raise ValueError(f"CSV missing required column '{output_column}'. Found: {reader.fieldnames}")

            for row in reader:
                self.add_row(dataset_id, row[input_column], row[output_column])
                count += 1

        logger.info("Imported %d row(s) from %s into dataset %s", count, csv_path, dataset_id)
        return count

    def get_dataset(self, dataset_id: str) -> Dict[str, Any]:
        """Fetch full dataset details including rows.

        Args:
            dataset_id: The dataset to retrieve.

        Returns:
            Dataset object with nested rows.
        """
        return self.client.get_dataset(dataset_id)

    def delete_dataset(self, dataset_id: str) -> None:
        """Delete a dataset by ID."""
        self.client.delete_dataset(dataset_id)
        logger.info("Deleted dataset %s", dataset_id)
