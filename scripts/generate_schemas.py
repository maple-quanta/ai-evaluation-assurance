#!/usr/bin/env python3
"""Regenerate the JSON schemas in ``schemas/`` from the Pydantic models.

The models are the source of truth. Running this script keeps the published
schemas in step with them, and ``tests/test_schemas.py`` fails if they drift.

    python scripts/generate_schemas.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from maplequanta_eval.models.claim import Claim, ClaimAssessment  # noqa: E402
from maplequanta_eval.models.failure import FailureRecord  # noqa: E402
from maplequanta_eval.models.record import EvaluationRecord  # noqa: E402

SCHEMA_DIR = ROOT / "schemas"
BASE_ID = "https://maplequanta.ca/schemas/mq-eva/1.0.0"

TARGETS = [
    (EvaluationRecord, "evaluation-record.schema.json", "MQ-EVA Evaluation Record"),
    (Claim, "evaluation-claim.schema.json", "MQ-EVA Evaluation Claim"),
    (ClaimAssessment, "claim-assessment.schema.json", "MQ-EVA Claim Assessment"),
    (FailureRecord, "failure-record.schema.json", "MQ-EVA Failure Record"),
]


def build(model: type, filename: str, title: str) -> dict:
    schema = model.model_json_schema(mode="validation")
    schema["$schema"] = "https://json-schema.org/draft/2020-12/schema"
    schema["$id"] = f"{BASE_ID}/{filename}"
    schema["title"] = title
    return schema


def main() -> int:
    SCHEMA_DIR.mkdir(parents=True, exist_ok=True)
    for model, filename, title in TARGETS:
        path = SCHEMA_DIR / filename
        path.write_text(
            json.dumps(build(model, filename, title), indent=2, sort_keys=False) + "\n",
            encoding="utf-8",
        )
        print(f"wrote {path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
