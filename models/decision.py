from dataclasses import dataclass
from typing import List
from .violation import Violation


@dataclass
class FinalDecision:
    """
    Final compliance decision after conflict resolution and reasoning.
    """
    invoice_id: str

    status: str                 # PASS / FAIL / REVIEW
    confidence_score: float     # 0.0 to 1.0

    violations: List[Violation]
    reasoning_summary: str

    escalate_to_human: bool
    recommended_action: str
