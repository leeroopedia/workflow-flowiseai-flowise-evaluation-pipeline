#!/usr/bin/env python3
"""
Re-run an existing evaluation to create a new version.

Usage:
    python scripts/rerun_evaluation.py --eval-id <EVALUATION_ID>
    python scripts/rerun_evaluation.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.client.flowise_client import FlowiseClient
from src.evaluations.runner import EvaluationRunner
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
    parser.add_argument("--config", default="config/default.yaml", help="Config file")
    parser.add_argument("--base-url", help="Flowise server URL")
    parser.add_argument("--api-key", help="Flowise API key")
    parser.add_argument("--eval-id", required=True, help="Evaluation ID to re-run")
    args = parser.parse_args()

    config = load_config(args.config)
    base_url = args.base_url or config["flowise"].get("base_url", "http://localhost:3000")
    api_key = args.api_key or config["flowise"].get("api_key", "")

    client = FlowiseClient(base_url=base_url, api_key=api_key)
    runner = EvaluationRunner(client)

    # Check if outdated first
    outdated = runner.check_outdated(args.eval_id)
    if isinstance(outdated, dict) and outdated.get("isOutdated"):
        logger.warning("Evaluation is outdated — underlying flow or dataset has changed")

    logger.info("Re-running evaluation %s...", args.eval_id)
    runner.run_again(args.eval_id)
    logger.info("Re-run initiated. A new version will appear in the evaluations list.")

    # Show versions
    versions = runner.get_versions(args.eval_id)
    if versions:
        logger.info("Version history:")
        for v in versions:
            logger.info("  Version %s: id=%s, date=%s", v.get("version"), v.get("id"), v.get("runDate"))


if __name__ == "__main__":
    main()
