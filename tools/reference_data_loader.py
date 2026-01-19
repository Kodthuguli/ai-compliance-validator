import json
import yaml
import pandas as pd
from pathlib import Path
from functools import lru_cache


# Root data directory
DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@lru_cache
def load_vendor_registry() -> dict:
    """
    Loads vendor registry data and indexes it by GSTIN.
    Used for seller validation, GSTIN status checks, and first-time vendor detection.
    """
    file_path = DATA_DIR / "vendor_registry.json"
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    vendors_by_gstin = {}
    for vendor in data.get("vendors", []):
        gstin = vendor.get("gstin")
        if gstin:
            vendors_by_gstin[gstin.upper()] = vendor

    return vendors_by_gstin


@lru_cache
def load_hsn_sac_codes() -> dict:
    """
    Loads HSN/SAC master data.
    Used to validate HSN/SAC codes and map expected GST categories.
    """
    file_path = DATA_DIR / "hsn_sac_codes.json"
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


@lru_cache
def load_gst_rate_schedule() -> pd.DataFrame:
    """
    Loads GST rate schedule with historical validity.
    Enables date-based GST rate determination.
    """
    file_path = DATA_DIR / "gst_rates_schedule.xlsx"
    df = pd.read_excel(file_path)

    # Normalize column names for consistent access
    df.columns = [col.lower().strip() for col in df.columns]

    return df


@lru_cache
def load_tds_sections() -> dict:
    """
    Loads TDS applicability rules, thresholds, and rates.
    Used for TDS section determination and aggregate threshold tracking.
    """
    file_path = DATA_DIR / "tds_sections.json"
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


@lru_cache
def load_company_policy() -> dict:
    """
    Loads internal company policy rules.
    These are business constraints, not statutory regulations.
    """
    file_path = DATA_DIR / "company_policy.yaml"
    with open(file_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


@lru_cache
def load_historical_decisions() -> list:
    """
    Loads historical compliance decisions.
    IMPORTANT:
    - These decisions are NOT authoritative
    - Some entries are intentionally incorrect
    - Used only as contextual signals for reasoning
    """
    file_path = DATA_DIR / "historical_decisions.jsonl"
    decisions = []

    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            try:
                decisions.append(json.loads(line))
            except json.JSONDecodeError:
                # Skip malformed lines gracefully
                continue

    return decisions
