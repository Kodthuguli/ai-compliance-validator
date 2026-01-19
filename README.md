AI Agentic compliance validator

Overview
This project implements an Agentic AI Compliance Validator for invoices.The system validates invoices against Indian GST and TDS regulations using a multi-agent architecture, deterministic rule engines, external tool integrations, and selective LLM-based reasoning.

Architecture Overview
Input Invoice(s) -> Extractor Agent(normalizes data)-> Validator Agent(deterministic rules A–E)->Resolver Agent(ambiguity handling + LLM reasoning)->Reporter Agent(compliance report generation)

Tool Integration
1.GST Portal Mock API
Used for GSTIN validation and regulatory verification
2.TDS Calculator
Centralized TDS rate logic
3.Database (SQLite)
Optional state management for duplicate detection and cross-invoice checks

Human-in-the-Loop
Invoices are escalated for manual review when:
1.Confidence score < 70%
2.High-risk violations detected
3.High-value invoices
4.Regulatory ambiguity exists
5.Escalation is explicit in both logs and reports.

Observability
The system logs:
1.Agent-level reasoning
2.Tool calls and outcomes
3.Decision confidence scores
4.Processing time per invoice
5.LLM usage and cost

Logs are written to:
logs/processing.log

Prerequisites
1.Python 3.10+
2.uv installed
4.Initialize the project
	uv init
5.Install dependencies
	uv sync
6.Create .env file with following details
	GROQ_API_KEY=groq-api-key
	ENABLE_DB_STATE=false

How to run:
1.Single Invoice (Real-time)
uv run python main.py --input realtime_invoice.json --mode single

2.Bulk Invoice Processing
uv run python main.py --input data/test_invoices.json --mode batch

Reports are saved in:
reports/ - folder

