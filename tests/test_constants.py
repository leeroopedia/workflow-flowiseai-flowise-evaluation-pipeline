"""Tests for evaluator constant definitions."""

from src.evaluators.constants import (
    EVALUATOR_TYPES,
    JSON_EVALUATORS,
    NUMERIC_EVALUATORS,
    NUMERIC_OPERATORS,
    SAMPLE_PROMPTS,
    TEXT_EVALUATORS,
)


def test_evaluator_types_has_four_categories():
    assert len(EVALUATOR_TYPES) == 4
    names = {t["name"] for t in EVALUATOR_TYPES}
    assert names == {"text", "json", "numeric", "llm"}


def test_text_evaluators_have_required_fields():
    for ev in TEXT_EVALUATORS:
        assert "name" in ev
        assert "label" in ev
        assert "description" in ev


def test_numeric_evaluators_have_required_fields():
    for ev in NUMERIC_EVALUATORS:
        assert "name" in ev
        assert "label" in ev


def test_numeric_operators_defined():
    names = {o["name"] for o in NUMERIC_OPERATORS}
    assert "equals" in names
    assert "lessThan" in names
    assert "greaterThan" in names


def test_sample_prompts_available():
    names = {p["name"] for p in SAMPLE_PROMPTS}
    assert "correctness" in names
    assert "hallucination" in names
    for p in SAMPLE_PROMPTS:
        assert "prompt" in p
        assert "output_schema" in p


def test_json_evaluators():
    names = {e["name"] for e in JSON_EVALUATORS}
    assert "IsValidJSON" in names
    assert "IsNotValidJSON" in names
