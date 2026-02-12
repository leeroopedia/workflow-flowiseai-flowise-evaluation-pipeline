#!/usr/bin/env python3
"""
Run the full Flowise evaluation pipeline end-to-end.

This script orchestrates the complete evaluation workflow:
  1. Create or reuse a dataset
  2. Create or reuse evaluators
  3. Launch an evaluation run
  4. Poll for results and display them

Usage:
    python scripts/run_pipeline.py --config config/default.yaml
    python scripts/run_pipeline.py --chatflow-id <ID> --dataset-id <ID>
    python scripts/run_pipeline.py --help
"""

import argparse
import json
import logging
import sys
from pathlib import Path

# Allow running from project root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.client.flowise_client import FlowiseClient
from src.datasets.manager import DatasetManager
from src.evaluators.manager import EvaluatorManager
from src.evaluations.runner import EvaluationRunner
from src.utils.config import load_config
from src.utils.formatting import format_results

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
    parser.add_argument("--base-url", help="Flowise server URL (overrides config)")
    parser.add_argument("--api-key", help="Flowise API key (overrides config)")
    parser.add_argument("--chatflow-id", required=True, nargs="+", help="One or more chatflow/agentflow IDs to evaluate")
    parser.add_argument("--chatflow-name", nargs="+", help="Display names for chatflows (optional, auto-detected if omitted)")
    parser.add_argument("--dataset-id", help="Existing dataset ID to use")
    parser.add_argument("--dataset-csv", help="CSV file to create a new dataset from")
    parser.add_argument("--dataset-name", default="eval-dataset", help="Name for a newly created dataset")
    parser.add_argument("--evaluator-ids", nargs="*", help="Existing evaluator IDs to apply")
    parser.add_argument("--eval-name", default="pipeline-run", help="Name for the evaluation run")
    parser.add_argument("--output-format", choices=["table", "json", "csv"], default="table", help="Output format")
    parser.add_argument("--output-file", help="Write results to this file instead of stdout")
    args = parser.parse_args()

    # Load config
    config = load_config(args.config)
    base_url = args.base_url or config["flowise"].get("base_url", "http://localhost:3000")
    api_key = args.api_key or config["flowise"].get("api_key", "")

    logger.info("Connecting to Flowise at %s", base_url)
    client = FlowiseClient(base_url=base_url, api_key=api_key)
    dm = DatasetManager(client)
    em = EvaluatorManager(client)
    runner = EvaluationRunner(client)

    # Step 1: Resolve dataset
    dataset_id = args.dataset_id
    if not dataset_id:
        if not args.dataset_csv:
            logger.error("Provide either --dataset-id or --dataset-csv")
            sys.exit(1)
        logger.info("Creating dataset from CSV: %s", args.dataset_csv)
        ds = dm.create_dataset(args.dataset_name, f"Imported from {args.dataset_csv}")
        dataset_id = ds["id"]
        count = dm.import_csv(dataset_id, args.dataset_csv)
        logger.info("Imported %d rows into dataset %s", count, dataset_id)
    else:
        logger.info("Using existing dataset: %s", dataset_id)

    # Step 2: Resolve evaluators
    simple_eval_ids = args.evaluator_ids or []
    if simple_eval_ids:
        logger.info("Using evaluators: %s", simple_eval_ids)
    else:
        logger.info("No evaluators specified — evaluation will compute metrics only")

    # Step 3: Resolve chatflow names
    chatflow_ids = args.chatflow_id
    chatflow_names = args.chatflow_name or [f"flow-{i+1}" for i in range(len(chatflow_ids))]
    if len(chatflow_names) != len(chatflow_ids):
        logger.error("Number of --chatflow-name values must match --chatflow-id values")
        sys.exit(1)

    # Step 4: Create evaluation
    logger.info("Creating evaluation run '%s'...", args.eval_name)
    result = runner.create_evaluation(
        name=args.eval_name,
        dataset_id=dataset_id,
        chatflow_ids=chatflow_ids,
        chatflow_names=chatflow_names,
        simple_evaluator_ids=simple_eval_ids,
    )

    # Step 5: Display results
    if isinstance(result, list) and len(result) > 0:
        eval_id = result[0].get("id")
    elif isinstance(result, dict):
        eval_id = result.get("id")
    else:
        logger.info("Evaluation submitted. Raw response:\n%s", json.dumps(result, indent=2, default=str))
        return

    if eval_id:
        logger.info("Evaluation ID: %s — fetching results...", eval_id)
        evaluation = runner.get_results(eval_id)
        output = format_results(evaluation, fmt=args.output_format)

        if args.output_file:
            Path(args.output_file).parent.mkdir(parents=True, exist_ok=True)
            Path(args.output_file).write_text(output, encoding="utf-8")
            logger.info("Results written to %s", args.output_file)
        else:
            print(output)
    else:
        logger.info("Evaluation submitted. Response:\n%s", json.dumps(result, indent=2, default=str))

    logger.info("Pipeline completed successfully!")


if __name__ == "__main__":
    main()
