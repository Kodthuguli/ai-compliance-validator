import json
import os
from typing import Dict, List
from datetime import datetime

from models.decision import FinalDecision
from models.violation import Violation
from logs.logger import get_logger


class ReporterAgent:
    """
    Reporter Agent
    --------------
    Generates actionable compliance reports from FinalDecision objects
    and persists them to the reports directory.
    """

    def __init__(self, output_dir: str = "reports"):
        self.output_dir = output_dir
        self.logger = get_logger("ReporterAgent")
        os.makedirs(self.output_dir, exist_ok=True)

    def generate_report(self, decision: FinalDecision) -> Dict:
        """
        Generates a structured JSON-style report for a single invoice.
        """

        return {
            "invoice_id": decision.invoice_id,
            "final_status": decision.status,
            "confidence_score": round(decision.confidence_score, 2),
            "escalate_to_human": decision.escalate_to_human,
            "recommended_action": decision.recommended_action,
            "reasoning_summary": decision.reasoning_summary,
            "violations": self._format_violations(decision.violations),
            "generated_at": datetime.utcnow().isoformat()
        }

    def generate_bulk_report(
        self,
        decisions: List[FinalDecision]
    ) -> Dict:
        """
        Generates a consolidated report for multiple invoices
        and saves it to the reports directory.
        """

        timestamp = datetime.utcnow().strftime("%Y-%m-%d_%H-%M-%S")
        file_name = f"compliance_report_{timestamp}.json"
        file_path = os.path.join(self.output_dir, file_name)

        report = {
            "generated_at": datetime.utcnow().isoformat(),
            "summary": {
                "total_invoices": len(decisions),
                "passed": sum(1 for d in decisions if d.status == "PASS"),
                "failed": sum(1 for d in decisions if d.status == "FAIL"),
                "review_required": sum(1 for d in decisions if d.status == "REVIEW"),
                "escalations": sum(d.escalate_to_human for d in decisions),
            },
            "reports": [
                self.generate_report(decision)
                for decision in decisions
            ]
        }

        # Persist report to file
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)

        # Optional: maintain latest report pointer
        latest_path = os.path.join(self.output_dir, "latest_report.json")
        with open(latest_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)

        self.logger.info(
            f"Compliance report generated at {file_path}"
        )

        return report

    def _format_violations(self, violations: List[Violation]) -> List[Dict]:
        """
        Converts Violation objects into report-friendly dictionaries.
        """

        return [
            {
                "code": v.code,
                "category": v.category,
                "rule_id": v.rule_id,
                "severity": v.severity,
                "description": v.description,
                "suggested_action": v.suggested_action
            }
            for v in violations
        ]
