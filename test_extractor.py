from pipeline.compliance_pipeline import CompliancePipeline
from agents.reporter_agent import ReporterAgent

# Step 1: Run the pipeline
pipeline = CompliancePipeline()
decisions = pipeline.process_invoices_from_json("data/test_invoices.json")

# Step 2: Generate report
reporter = ReporterAgent()
report = reporter.generate_bulk_report(decisions)

# Step 3: Print report
print(report)
