"""MQ-EVA — Maple Quanta Evaluation Assurance.

Tooling for recording, validating, and reporting on AI evaluation evidence.

Every derived measure in this package is computed from the record by documented,
testable code. No weighting is hidden, and there is no composite score: an
assurance conclusion that cannot be recomputed from its inputs is not auditable.

All processing is local. Nothing in this package makes a network call.
"""

from maplequanta_eval.confidence import derive_confidence
from maplequanta_eval.coverage import compute_coverage
from maplequanta_eval.exposure import build_profile, determine_mcef
from maplequanta_eval.gap import compute_peg
from maplequanta_eval.reproduction import assess_reproduction, not_reproducible
from maplequanta_eval.validate import validate_record

__version__ = "1.0.0"

__all__ = [
    "__version__",
    "assess_reproduction",
    "build_profile",
    "compute_coverage",
    "compute_peg",
    "derive_confidence",
    "determine_mcef",
    "not_reproducible",
    "validate_record",
]
