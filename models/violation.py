from dataclasses import dataclass
from typing import Optional


@dataclass
class Violation:
    """
    Represents a single compliance violation or warning.
    Maps directly to the 58-point validation framework.
    """
    code: str                  
    category: str              
    description: str           
    severity: str              

    rule_id: Optional[str] = None   # e.g. B6, D2
    suggested_action: Optional[str] = None
