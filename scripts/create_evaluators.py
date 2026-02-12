#!/usr/bin/env python3
"""
Create evaluators on a Flowise instance.

Supports creating text, JSON, numeric, and LLM-based evaluators
interactively or from command-line arguments.

Usage:
    python scripts/create_evaluators.py --type text --name "Contains Python" --operator ContainsAny --value "Python,python"
    python scripts/create_evaluators.py --type numeric --name "Fast response" --measure apiLatency --operator lessThan --value 5000
    python scripts/create_evaluators.py --type llm --sample correctness
    python scripts/create_evaluators.py --list
    python scripts/create_evaluators.py --help
"""

import argparse
import json
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.client.flowise_client import FlowiseClient
from src.evaluators.constants import NUMERIC_EVALUATORS, NUMERIC_OPERATORS, TEXT_EVALUATORS, SAMPLE_PROMPTS
from src.evaluators.manager import EvaluatorManager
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
    parser.add_argument("--list", action="store_true", help="List all existing evaluators")
    parser.add_argument("--type", choices=["text", "json", "numeric", "llm"], help="Evaluator type")
    parser.add_argument("--name", help="Evaluator display name")
    parser.add_argument("--operator", help="Operator (text/JSON: ContainsAny, etc. Numeric: lessThan, etc.)")
    parser.add_argument("--value", help="Target value (text: comma-separated strings, numeric: threshold)")
    parser.add_argument("--measure", help="Numeric metric (totalTokens, apiLatency, etc.)")
    parser.add_argument("--sample", help="Create LLM evaluator from sample (correctness, hallucination)")
    args = parser.parse_args()

    config = load_config(args.config)
    base_url = args.base_url or config["flowise"].get("base_url", "http://localhost:3000")
    api_key = args.api_key or config["flowise"].get("api_key", "")

    client = FlowiseClient(base_url=base_url, api_key=api_key)
    em = EvaluatorManager(client)

    if args.list:
        evaluators = em.list_evaluators()
        for ev in evaluators:
            print(f"  [{ev.get('type', '?')}] {ev.get('name', '?')} (id={ev.get('id', '?')})")
        return

    if args.sample:
        result = em.create_from_sample(args.sample, args.name)
        print(f"LLM Evaluator created: id={result.get('id')}")
        return

    if not args.type or not args.name:
        parser.error("--type and --name are required when creating an evaluator")

    if args.type == "text":
        if not args.operator or not args.value:
            parser.error("Text evaluators require --operator and --value")
        result = em.create_text_evaluator(args.name, args.operator, args.value)

    elif args.type == "json":
        if not args.operator:
            parser.error("JSON evaluators require --operator (IsValidJSON or IsNotValidJSON)")
        result = em.create_json_evaluator(args.name, args.operator)

    elif args.type == "numeric":
        if not args.measure or not args.operator or not args.value:
            parser.error("Numeric evaluators require --measure, --operator, and --value")
        result = em.create_numeric_evaluator(args.name, args.measure, args.operator, float(args.value))

    elif args.type == "llm":
        parser.error("Use --sample for LLM evaluators, or call the API directly for custom prompts")
        return

    print(f"Evaluator created: id={result.get('id')}")


if __name__ == "__main__":
    main()
