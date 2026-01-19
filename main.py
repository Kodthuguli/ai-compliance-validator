import argparse
import json

from pipeline.compliance_pipeline import CompliancePipeline
from agents.extractor_agent import ExtractorAgent
from agents.reporter_agent import ReporterAgent


def run_single_invoice(file_path: str):
    """
    Process a single invoice JSON file.
    """
    pipeline = CompliancePipeline()
    extractor = ExtractorAgent()
    reporter = ReporterAgent()

    with open(file_path, "r", encoding="utf-8") as f:
        raw_invoice = json.load(f)

    invoice = extractor._parse_single_invoice(raw_invoice)
    decision = pipeline.process_single_invoice(invoice)

    report = reporter.generate_report(decision)

    print("\n========== FINAL DECISION ==========\n")
    print(report)
    print("\n===================================\n")


def run_batch(file_path: str):
    """
    Process a batch invoice JSON file and generate a compliance report.
    """
    pipeline = CompliancePipeline()
    reporter = ReporterAgent()

    decisions = pipeline.process_invoices_from_json(file_path)

    print("\n========== BATCH DECISIONS ==========\n")
    for decision in decisions:
        print(decision)
        print("-" * 40)

    # Generate and persist report
    report = reporter.generate_bulk_report(decisions)

    print("\n========== COMPLIANCE REPORT SUMMARY ==========\n")
    print(report["summary"])
    print("\nReport saved in 'reports/' directory.")
    print("\n==============================================\n")


def main():
    parser = argparse.ArgumentParser(
        description="AI Compliance Validator CLI"
    )

    parser.add_argument(
        "--input",
        required=True,
        help="Path to invoice JSON file (single or batch)"
    )

    parser.add_argument(
        "--mode",
        choices=["single", "batch"],
        default="single",
        help="Processing mode: single or batch (default: single)"
    )

    args = parser.parse_args()

    if args.mode == "single":
        run_single_invoice(args.input)
    else:
        run_batch(args.input)


if __name__ == "__main__":
    main()
