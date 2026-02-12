#!/usr/bin/env python3
"""
Create an evaluation dataset on a Flowise instance.

Supports creating an empty dataset or importing rows from a CSV file.

Usage:
    python scripts/create_dataset.py --name "QA Test Set" --csv examples/sample_dataset.csv
    python scripts/create_dataset.py --name "Empty Set" --description "Will add rows later"
    python scripts/create_dataset.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.client.flowise_client import FlowiseClient
from src.datasets.manager import DatasetManager
from src.utils.config import load_config

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--config", default="config/default.yaml", help="Path to YAML config file")
    parser.add_argument("--base-url", help="Flowise server URL")
    parser.add_argument("--api-key", help="Flowise API key")
    parser.add_argument("--name", required=True, help="Dataset name")
    parser.add_argument("--description", default="", help="Dataset description")
    parser.add_argument("--csv", help="CSV file to import (columns: input, expected_output)")
    parser.add_argument("--input-column", default="input", help="CSV column for input (default: input)")
    parser.add_argument("--output-column", default="expected_output", help="CSV column for expected output")
    args = parser.parse_args()

    config = load_config(args.config)
    base_url = args.base_url or config["flowise"].get("base_url", "http://localhost:3000")
    api_key = args.api_key or config["flowise"].get("api_key", "")

    client = FlowiseClient(base_url=base_url, api_key=api_key)
    dm = DatasetManager(client)

    logger.info("Creating dataset '%s'...", args.name)
    dataset = dm.create_dataset(args.name, args.description)
    dataset_id = dataset["id"]
    logger.info("Dataset created: id=%s", dataset_id)

    if args.csv:
        count = dm.import_csv(
            dataset_id,
            args.csv,
            input_column=args.input_column,
            output_column=args.output_column,
        )
        logger.info("Imported %d rows from %s", count, args.csv)

    print(f"Dataset ID: {dataset_id}")


if __name__ == "__main__":
    main()
