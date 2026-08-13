"""Local file I/O for MQ-EVA records.

Everything in this module reads from and writes to the local filesystem. No
record is transmitted anywhere. There is no telemetry, no update check, and no
network call in this package — evaluation records routinely contain commercially
sensitive and sometimes personal material, and the tooling is built for
environments where that cannot leave the machine.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import TypeVar

from pydantic import BaseModel

from maplequanta_eval.models.claim import Claim, ClaimAssessment
from maplequanta_eval.models.failure import FailureRecord
from maplequanta_eval.models.record import EvaluationRecord

T = TypeVar("T", bound=BaseModel)


def load_json(path: Path | str) -> object:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_model(model: type[T], path: Path | str) -> T:
    """Load and validate a single record."""
    return model.model_validate(load_json(path))


def load_models(model: type[T], path: Path | str) -> list[T]:
    """Load a JSON array of records, or a single record, as a list."""
    data = load_json(path)
    if isinstance(data, list):
        return [model.model_validate(item) for item in data]
    return [model.model_validate(data)]


def write_model(instance: BaseModel, path: Path | str) -> None:
    """Write a record as indented JSON, creating parent directories as needed."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        instance.model_dump_json(indent=2, exclude_none=False) + "\n",
        encoding="utf-8",
    )


def load_evaluation(path: Path | str) -> EvaluationRecord:
    return load_model(EvaluationRecord, path)


def load_claims(path: Path | str) -> list[Claim]:
    return load_models(Claim, path)


def load_assessments(path: Path | str) -> list[ClaimAssessment]:
    return load_models(ClaimAssessment, path)


def load_failures(path: Path | str) -> list[FailureRecord]:
    return load_models(FailureRecord, path)
