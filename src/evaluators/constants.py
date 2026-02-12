"""
Evaluator type definitions, operators, and sample LLM grading prompts.

These constants mirror the evaluator system built into Flowise
(see ``evaluatorConstant.js`` and ``evaluationPrompts.js`` in the
Flowise UI source).
"""

from typing import Any, Dict, List

# ---------------------------------------------------------------------------
# Evaluator categories
# ---------------------------------------------------------------------------

EVALUATOR_TYPES: List[Dict[str, str]] = [
    {
        "name": "text",
        "label": "Evaluate Result (Text Based)",
        "description": "Set of evaluators to check string patterns in chatflow responses.",
    },
    {
        "name": "json",
        "label": "Evaluate Result (JSON)",
        "description": "Set of evaluators to validate JSON structure in chatflow responses.",
    },
    {
        "name": "numeric",
        "label": "Evaluate Metrics (Numeric)",
        "description": "Evaluators that check numeric metrics (latency, tokens, cost, response length).",
    },
    {
        "name": "llm",
        "label": "LLM based Grading (JSON)",
        "description": "Post-execution grading using an LLM with structured JSON output.",
    },
]

# ---------------------------------------------------------------------------
# Text-based evaluators
# ---------------------------------------------------------------------------

TEXT_EVALUATORS: List[Dict[str, str]] = [
    {"name": "ContainsAny", "label": "Contains Any",
     "description": "Returns true if any of the specified comma-separated values are present in the response."},
    {"name": "ContainsAll", "label": "Contains All",
     "description": "Returns true if ALL of the specified comma-separated values are present in the response."},
    {"name": "DoesNotContainAny", "label": "Does Not Contain Any",
     "description": "Returns true if none of the specified comma-separated values are present in the response."},
    {"name": "DoesNotContainAll", "label": "Does Not Contain All",
     "description": "Returns true if not all of the specified comma-separated values are present in the response."},
    {"name": "StartsWith", "label": "Starts With",
     "description": "Returns true if the response starts with the specified value."},
    {"name": "NotStartsWith", "label": "Does Not Start With",
     "description": "Returns true if the response does not start with the specified value."},
]

# ---------------------------------------------------------------------------
# JSON evaluators
# ---------------------------------------------------------------------------

JSON_EVALUATORS: List[Dict[str, str]] = [
    {"name": "IsValidJSON", "label": "Is Valid JSON",
     "description": "Returns true if the response is valid JSON."},
    {"name": "IsNotValidJSON", "label": "Is Not Valid JSON",
     "description": "Returns true if the response is not valid JSON."},
]

# ---------------------------------------------------------------------------
# Numeric evaluators
# ---------------------------------------------------------------------------

NUMERIC_EVALUATORS: List[Dict[str, str]] = [
    {"name": "totalTokens", "label": "Total Tokens",
     "description": "Sum of prompt tokens and completion tokens."},
    {"name": "promptTokens", "label": "Prompt Tokens",
     "description": "Number of tokens in the prompt."},
    {"name": "completionTokens", "label": "Completion Tokens",
     "description": "Number of tokens generated in the response."},
    {"name": "apiLatency", "label": "Total API Latency",
     "description": "Total time for the Flowise prediction API call (ms)."},
    {"name": "llm", "label": "LLM Latency",
     "description": "Actual LLM invocation time (ms)."},
    {"name": "chain", "label": "Chatflow Latency",
     "description": "Time spent executing the chatflow (ms)."},
    {"name": "responseLength", "label": "Output Chars Length",
     "description": "Number of characters in the response."},
]

# ---------------------------------------------------------------------------
# Numeric comparison operators
# ---------------------------------------------------------------------------

NUMERIC_OPERATORS: List[Dict[str, str]] = [
    {"name": "equals", "label": "Equals"},
    {"name": "notEquals", "label": "Not Equals"},
    {"name": "greaterThan", "label": "Greater Than"},
    {"name": "lessThan", "label": "Less Than"},
    {"name": "greaterThanOrEquals", "label": "Greater Than or Equals"},
    {"name": "lessThanOrEquals", "label": "Less Than or Equals"},
]

# ---------------------------------------------------------------------------
# Sample LLM evaluation prompts
# ---------------------------------------------------------------------------

SAMPLE_PROMPTS: List[Dict[str, Any]] = [
    {
        "name": "correctness",
        "label": "Correctness",
        "output_schema": [
            {"id": 1, "property": "score", "description": "graded score", "type": "number", "required": True},
        ],
        "prompt": (
            "Respond with a numeric score based on how well the following response "
            "compares to the ground truth. Grade only based on the expected response:\n\n"
            "Ground Truth: {expectedOutput}\n\n"
            "DATA:\n---------\nResponse: {actualOutput}\n---------\n\n"
            "Do not include any other information in your response. "
            "A score of 1 means the answer is not at all grounded in the ground truth, "
            "a score of 5 means it contains some similar information, "
            "and a score of 10 means it is fully grounded and similar. "
            "Provide a score between 1 and 10."
        ),
    },
    {
        "name": "hallucination",
        "label": "Hallucination",
        "output_schema": [
            {"id": 1, "property": "score", "description": "score between 0 and 1", "type": "number", "required": True},
            {"id": 2, "property": "reasoning", "description": "one sentence reasoning", "type": "string", "required": True},
        ],
        "prompt": (
            "Evaluate the degree of hallucination in the generation on a continuous "
            "scale from 0 to 1. A generation can be considered to hallucinate (Score: 1) "
            "if it does not align with established knowledge, verifiable data, or logical "
            "inference.\n\nInput:\nQuery: {question}\nGeneration: {actualOutput}\n\n"
            "Think step by step."
        ),
    },
]
