"""Tests for output formatting."""

import json

from src.utils.formatting import format_results


SAMPLE_EVALUATION = {
    "name": "test-eval",
    "runDate": "2025-01-15T10:00:00Z",
    "versionNo": 1,
    "versionCount": 1,
    "chatflowName": '["My Chatflow"]',
    "chatflowId": '["abc-123"]',
    "average_metrics": '{"passPcnt": 80, "passCount": 4, "failCount": 1, "errorCount": 0, "averageLatency": 1200}',
    "rows": [
        {
            "input": "What is Python?",
            "expectedOutput": "A programming language",
            "actualOutput": '["Python is a programming language"]',
            "metrics": '[{"totalTokens": 150, "apiLatency": 1100}]',
            "evaluators": "[]",
        }
    ],
}


def test_format_json():
    output = format_results(SAMPLE_EVALUATION, fmt="json")
    parsed = json.loads(output)
    assert parsed["name"] == "test-eval"


def test_format_csv():
    output = format_results(SAMPLE_EVALUATION, fmt="csv")
    lines = output.strip().split("\n")
    assert len(lines) == 2  # header + 1 data row
    assert "input" in lines[0].lower()


def test_format_table():
    output = format_results(SAMPLE_EVALUATION, fmt="table")
    assert "test-eval" in output
    assert "Pass Rate" in output
