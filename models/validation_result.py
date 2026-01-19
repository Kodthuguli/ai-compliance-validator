from dataclasses import dataclass, field
from typing import List
from .violation import Violation


@dataclass
class ValidationResult:
    """
    Output of deterministic rule-based validation.
    No AI reasoning or confidence scoring here.
    """
    invoice_id: str

    violations: List[Violation] = field(default_factory=list)
    passed_checks: List[str] = field(default_factory=list)
    failed_checks: List[str] = field(default_factory=list)
