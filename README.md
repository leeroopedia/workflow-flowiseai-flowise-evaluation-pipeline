# Flowise Evaluation Pipeline

> Systematically evaluate chatflow and agent flow quality using datasets, automated evaluators, and LLM-based grading against a Flowise instance.

## Overview

### What is this?

A Python toolkit that automates the process of testing and benchmarking AI chatflows built with [Flowise](https://github.com/FlowiseAI/Flowise). It lets you create test datasets, define pass/fail criteria, run evaluations across one or more flows, and compare results over time — all from the command line or as a library.

### Why use this?

Manually testing chatflow quality is tedious and inconsistent. Without systematic evaluation, you cannot reliably answer questions like "Did my prompt change improve accuracy?" or "Is this flow slower than before?" This pipeline automates the entire evaluation loop: send test inputs to your flows, capture responses and metrics (tokens, latency, cost), apply evaluators, and produce structured reports.

### When to use this?

Use this pipeline when you need to:

- Validate chatflow responses against expected outputs before deploying to production
- Enforce performance budgets (latency, token usage) across flow versions
- Compare multiple flows or model configurations against the same test set
- Track quality trends over time with versioned evaluation runs

**Example use cases:**
- Regression testing after updating a chatflow's system prompt or model
- Benchmarking two different LLM providers on the same Q&A dataset
- Enforcing that API latency stays below a threshold after adding RAG retrieval
- Using an LLM judge to score response correctness or detect hallucination

---

## Quick Start

### Prerequisites

- Python 3.10+
- A running [Flowise](https://github.com/FlowiseAI/Flowise) instance (v2.0+)
- At least one deployed chatflow or agent flow

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-flowiseai-flowise-evaluation-pipeline.git
cd workflow-flowiseai-flowise-evaluation-pipeline
pip install -r requirements.txt
```

### Basic Usage

```bash
# Set your Flowise connection details
export FLOWISE_BASE_URL="http://localhost:3000"
export FLOWISE_API_KEY="your-api-key"  # optional, if auth is enabled

# Run the full pipeline with a CSV dataset
python scripts/run_pipeline.py \
  --chatflow-id abc123-def456 \
  --chatflow-name "My Chatflow" \
  --dataset-csv examples/sample_dataset.csv \
  --dataset-name "QA Test Set" \
  --eval-name "baseline-run"
```

---

## Project Structure

```
workflow-flowiseai-flowise-evaluation-pipeline/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── default.yaml              # Default pipeline configuration
├── src/
│   ├── __init__.py
│   ├── client/
│   │   ├── __init__.py
│   │   └── flowise_client.py     # HTTP client for all Flowise API endpoints
│   ├── datasets/
│   │   ├── __init__.py
│   │   └── manager.py            # Create datasets, add rows, import CSV
│   ├── evaluators/
│   │   ├── __init__.py
│   │   ├── constants.py          # Evaluator types, operators, sample prompts
│   │   └── manager.py            # Create and manage evaluators
│   ├── evaluations/
│   │   ├── __init__.py
│   │   └── runner.py             # Run evaluations, fetch results, compare versions
│   └── utils/
│       ├── __init__.py
│       ├── config.py             # YAML config loading with env-var overrides
│       └── formatting.py         # Render results as table, JSON, or CSV
├── scripts/
│   ├── run_pipeline.py           # Full end-to-end pipeline
│   ├── create_dataset.py         # Create/import datasets
│   ├── create_evaluators.py      # Create evaluators
│   ├── view_results.py           # View evaluation results and versions
│   └── rerun_evaluation.py       # Re-run an evaluation
├── examples/
│   └── sample_dataset.csv        # Example dataset with 5 Q&A pairs
└── tests/
    ├── __init__.py
    ├── test_constants.py         # Evaluator constant validation
    ├── test_config.py            # Config loading tests
    └── test_formatting.py        # Output formatting tests
```

**Why this structure?** The pipeline maps cleanly to an evaluation/benchmarking domain. Each subdirectory under `src/` corresponds to a distinct step in the workflow: `datasets/` for test data, `evaluators/` for pass/fail criteria, `evaluations/` for running and analyzing. The `client/` module isolates all HTTP communication, and `scripts/` provides focused entry points for each operation.

---

## Configuration

The pipeline reads from `config/default.yaml` and allows environment variable overrides.

### Config File

```yaml
flowise:
  base_url: "http://localhost:3000"
  api_key: ""

evaluation:
  name: "evaluation-run"
  dataset_as_one_conversation: false

output:
  format: "table"  # table, json, or csv
```

### Environment Variables

| Variable | Overrides | Description |
|----------|-----------|-------------|
| `FLOWISE_BASE_URL` | `flowise.base_url` | Flowise server URL |
| `FLOWISE_API_KEY` | `flowise.api_key` | Bearer token for API auth |

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `flowise.base_url` | Flowise server root URL | `http://localhost:3000` |
| `flowise.api_key` | API key for authenticated access | `""` (no auth) |
| `evaluation.dataset_as_one_conversation` | Treat all dataset rows as a single conversation thread | `false` |
| `output.format` | Default output format | `table` |

---

## Detailed Usage

### Step 1: Create a Dataset

Datasets contain input/expected-output pairs that your chatflows will be tested against.

```bash
# From a CSV file
python scripts/create_dataset.py \
  --name "QA Regression Tests" \
  --csv examples/sample_dataset.csv

# Empty dataset (add rows via the Flowise UI)
python scripts/create_dataset.py \
  --name "Manual Test Set" \
  --description "Curated edge cases"
```

CSV format:
```csv
input,expected_output
"What is Python?","Python is a programming language..."
"Explain Docker","Docker is a containerization platform..."
```

### Step 2: Create Evaluators

Evaluators define pass/fail criteria applied to each response.

```bash
# Text evaluator: response must contain specific keywords
python scripts/create_evaluators.py \
  --type text \
  --name "Mentions Python" \
  --operator ContainsAny \
  --value "Python,python"

# Numeric evaluator: API latency must be under 5 seconds
python scripts/create_evaluators.py \
  --type numeric \
  --name "Fast Response" \
  --measure apiLatency \
  --operator lessThan \
  --value 5000

# LLM evaluator: use built-in correctness grading prompt
python scripts/create_evaluators.py \
  --sample correctness \
  --name "Correctness Score"

# List all evaluators
python scripts/create_evaluators.py --list
```

**Available text operators:** `ContainsAny`, `ContainsAll`, `DoesNotContainAny`, `DoesNotContainAll`, `StartsWith`, `NotStartsWith`

**Available numeric measures:** `totalTokens`, `promptTokens`, `completionTokens`, `apiLatency`, `llm`, `chain`, `responseLength`

**Available numeric operators:** `equals`, `notEquals`, `greaterThan`, `lessThan`, `greaterThanOrEquals`, `lessThanOrEquals`

### Step 3: Run the Full Pipeline

```bash
# Basic run with existing dataset
python scripts/run_pipeline.py \
  --chatflow-id <CHATFLOW_ID> \
  --chatflow-name "My Flow" \
  --dataset-id <DATASET_ID> \
  --eval-name "v1-baseline"

# Compare two flows against the same dataset
python scripts/run_pipeline.py \
  --chatflow-id <FLOW_A_ID> <FLOW_B_ID> \
  --chatflow-name "GPT-4 Flow" "Claude Flow" \
  --dataset-id <DATASET_ID> \
  --evaluator-ids <EVAL_1_ID> <EVAL_2_ID> \
  --eval-name "model-comparison"

# Export results as JSON
python scripts/run_pipeline.py \
  --chatflow-id <ID> \
  --dataset-csv data/test_cases.csv \
  --output-format json \
  --output-file output/results.json
```

### Step 4: View Results

```bash
# List all evaluations
python scripts/view_results.py --list

# View detailed results
python scripts/view_results.py --eval-id <EVALUATION_ID>

# Export as CSV
python scripts/view_results.py --eval-id <ID> --format csv --output results.csv

# Check version history
python scripts/view_results.py --eval-id <ID> --versions

# Check if evaluation is outdated
python scripts/view_results.py --eval-id <ID> --check-outdated
```

### Step 5: Iterate with Re-runs

After modifying your chatflow, re-run the evaluation to create a new version:

```bash
python scripts/rerun_evaluation.py --eval-id <EVALUATION_ID>
```

Each re-run creates a new version linked to the same evaluation, enabling side-by-side quality comparison.

---

## Using as a Library

You can also use the modules programmatically:

```python
from src.client import FlowiseClient
from src.datasets import DatasetManager
from src.evaluators import EvaluatorManager
from src.evaluations import EvaluationRunner

client = FlowiseClient("http://localhost:3000", api_key="your-key")

# Create dataset
dm = DatasetManager(client)
ds = dm.create_dataset("My Test Set")
dm.add_row(ds["id"], "What is AI?", "Artificial intelligence is...")

# Create evaluator
em = EvaluatorManager(client)
ev = em.create_text_evaluator("Has AI mention", "ContainsAny", "AI,artificial intelligence")

# Run evaluation
runner = EvaluationRunner(client)
result = runner.create_evaluation(
    name="quick-test",
    dataset_id=ds["id"],
    chatflow_ids=["your-chatflow-id"],
    chatflow_names=["My Chatflow"],
    simple_evaluator_ids=[ev["id"]],
)
```

---

## Development

### Running Tests

```bash
pip install pytest
pytest tests/ -v
```

### Code Style

The project uses standard Python conventions with type hints on all function signatures.

---

## References

- [Flowise GitHub Repository](https://github.com/FlowiseAI/Flowise) — the open-source UI visual tool for building LLM flows
- [Flowise Documentation](https://docs.flowiseai.com) — official docs covering evaluations, datasets, and API usage

---

## License

MIT
