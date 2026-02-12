"""
Output formatting utilities.

Renders evaluation results as a table, JSON, or CSV.
"""

import csv
import io
import json
import logging
from typing import Any, Dict, List

logger = logging.getLogger(__name__)


def format_results(evaluation: Dict[str, Any], fmt: str = "table") -> str:
    """Format evaluation results for display or export.

    Args:
        evaluation: Full evaluation object from ``EvaluationRunner.get_results``.
        fmt: Output format — ``"table"``, ``"json"``, or ``"csv"``.

    Returns:
        Formatted string.
    """
    if fmt == "json":
        return json.dumps(evaluation, indent=2, default=str)
    elif fmt == "csv":
        return _format_csv(evaluation)
    else:
        return _format_table(evaluation)


def _format_table(evaluation: Dict[str, Any]) -> str:
    """Render a human-readable table using the ``tabulate`` library."""
    try:
        from tabulate import tabulate
    except ImportError:
        logger.warning("tabulate not installed, falling back to simple format")
        return _format_simple(evaluation)

    rows_data = evaluation.get("rows", [])
    avg = evaluation.get("average_metrics", {})
    if isinstance(avg, str):
        avg = json.loads(avg)

    chatflow_names = evaluation.get("chatflowName", [])
    if isinstance(chatflow_names, str):
        chatflow_names = json.loads(chatflow_names)

    # Summary section
    lines = [
        f"Evaluation: {evaluation.get('name', 'N/A')}",
        f"Run Date:   {evaluation.get('runDate', 'N/A')}",
        f"Version:    {evaluation.get('versionNo', 'N/A')}/{evaluation.get('versionCount', 'N/A')}",
        f"Flows:      {', '.join(chatflow_names) if chatflow_names else 'N/A'}",
        "",
        "--- Aggregate Metrics ---",
        f"  Pass Rate:       {avg.get('passPcnt', 'N/A')}%",
        f"  Pass / Fail:     {avg.get('passCount', 0)} / {avg.get('failCount', 0)}",
        f"  Errors:          {avg.get('errorCount', 0)}",
        f"  Avg Latency:     {avg.get('averageLatency', 'N/A')} ms",
        "",
    ]

    # Per-row table
    if rows_data:
        table_rows = []
        for i, row in enumerate(rows_data):
            metrics = row.get("metrics", [])
            if isinstance(metrics, str):
                metrics = json.loads(metrics)
            actual = row.get("actualOutput", [])
            if isinstance(actual, str):
                actual = json.loads(actual)

            for flow_idx, flow_name in enumerate(chatflow_names):
                m = metrics[flow_idx] if flow_idx < len(metrics) else {}
                out = actual[flow_idx] if flow_idx < len(actual) else ""
                out_preview = (str(out)[:80] + "...") if len(str(out)) > 80 else str(out)
                table_rows.append([
                    i + 1,
                    flow_name,
                    (row.get("input", "")[:60] + "...") if len(row.get("input", "")) > 60 else row.get("input", ""),
                    out_preview,
                    m.get("totalTokens", "N/A"),
                    m.get("apiLatency", "N/A"),
                ])

        lines.append(tabulate(
            table_rows,
            headers=["#", "Flow", "Input", "Output", "Tokens", "Latency (ms)"],
            tablefmt="grid",
        ))

    return "\n".join(lines)


def _format_simple(evaluation: Dict[str, Any]) -> str:
    """Minimal formatting without tabulate."""
    return json.dumps(evaluation, indent=2, default=str)


def _format_csv(evaluation: Dict[str, Any]) -> str:
    """Render results as CSV."""
    rows_data = evaluation.get("rows", [])
    chatflow_names = evaluation.get("chatflowName", [])
    if isinstance(chatflow_names, str):
        chatflow_names = json.loads(chatflow_names)

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["row_num", "flow", "input", "expected_output", "actual_output", "total_tokens", "api_latency_ms"])

    for i, row in enumerate(rows_data):
        metrics = row.get("metrics", [])
        if isinstance(metrics, str):
            metrics = json.loads(metrics)
        actual = row.get("actualOutput", [])
        if isinstance(actual, str):
            actual = json.loads(actual)

        for flow_idx, flow_name in enumerate(chatflow_names):
            m = metrics[flow_idx] if flow_idx < len(metrics) else {}
            out = actual[flow_idx] if flow_idx < len(actual) else ""
            writer.writerow([
                i + 1,
                flow_name,
                row.get("input", ""),
                row.get("expectedOutput", ""),
                out,
                m.get("totalTokens", ""),
                m.get("apiLatency", ""),
            ])

    return output.getvalue()
