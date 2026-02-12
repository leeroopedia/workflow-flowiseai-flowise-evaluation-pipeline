#!/usr/bin/env python3
"""
View evaluation results from a Flowise instance.

Fetches and displays results for a specific evaluation run, or lists
all evaluation runs.

Usage:
    python scripts/view_results.py --list
    python scripts/view_results.py --eval-id <EVALUATION_ID>
    python scripts/view_results.py --eval-id <ID> --format json --output results.json
    python scripts/view_results.py --help
"""

import argparse
import json
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.client.flowise_client import FlowiseClient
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
    parser.add_argument("--config", default="config/default.yaml", help="Config file")
    parser.add_argument("--base-url", help="Flowise server URL")
    parser.add_argument("--api-key", help="Flowise API key")
    parser.add_argument("--list", action="store_true", help="List all evaluations")
    parser.add_argument("--eval-id", help="Evaluation ID to view")
    parser.add_argument("--versions", action="store_true", help="Show version history for --eval-id")
    parser.add_argument("--check-outdated", action="store_true", help="Check if evaluation is outdated")
    parser.add_argument("--format", choices=["table", "json", "csv"], default="table", help="Output format")
    parser.add_argument("--output", help="Write output to file")
    args = parser.parse_args()

    config = load_config(args.config)
    base_url = args.base_url or config["flowise"].get("base_url", "http://localhost:3000")
    api_key = args.api_key or config["flowise"].get("api_key", "")

    client = FlowiseClient(base_url=base_url, api_key=api_key)
    runner = EvaluationRunner(client)

    if args.list:
        evaluations = runner.list_evaluations()
        if not evaluations:
            print("No evaluations found.")
            return
        print(f"{'ID':<40} {'Name':<25} {'Status':<12} {'Run Date'}")
        print("-" * 100)
        for ev in evaluations:
            print(f"{ev.get('id', '?'):<40} {ev.get('name', '?'):<25} {ev.get('status', '?'):<12} {ev.get('runDate', '?')}")
        return

    if not args.eval_id:
        parser.error("Provide --eval-id or --list")

    if args.versions:
        versions = runner.get_versions(args.eval_id)
        if not versions:
            print("No versions found.")
            return
        for v in versions:
            print(f"  Version {v.get('version', '?')}: id={v.get('id', '?')}, date={v.get('runDate', '?')}")
        return

    if args.check_outdated:
        info = runner.check_outdated(args.eval_id)
        if info.get("isOutdated"):
            print("OUTDATED — the underlying flow or dataset has changed since this evaluation.")
        else:
            print("Up to date.")
        return

    # Fetch and display results
    evaluation = runner.get_results(args.eval_id)
    output = format_results(evaluation, fmt=args.format)

    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(output, encoding="utf-8")
        logger.info("Results written to %s", args.output)
    else:
        print(output)


if __name__ == "__main__":
    main()
