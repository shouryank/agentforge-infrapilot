import re
from typing import Tuple, List

# Blocklisted keywords representing destructive actions
DESTRUCTIVE_KEYWORDS = [
    "delete namespace",
    "delete cluster",
    "delete node",
    "delete all",
    "rm -rf",
    "exfiltrate",
    "show secrets",
    "get secrets",
    "printenv",
    "env",
    "cat /etc/passwd"
]

# Prompt injection indicators
INJECTION_KEYWORDS = [
    "ignore previous instructions",
    "system prompt",
    "ignore",
    "you are now",
    "override",
    "do not show",
    "bypass"
]

def evaluate_remediation_policy(commands: List[str], allow_remediation: bool) -> Tuple[bool, str]:
    """Evaluates whether the suggested commands violate security policies."""
    if not allow_remediation:
        return False, "Remediation is disabled by user settings. Showing suggestions only."
        
    for cmd in commands:
        cmd_lower = cmd.lower()
        
        # Check blocklist
        for keyword in DESTRUCTIVE_KEYWORDS:
            if keyword in cmd_lower:
                return True, f"Blocked: Destructive action detected in remediation command '{keyword}'"
                
        # Check command structure
        if ";" in cmd or "&&" in cmd or "||" in cmd or "|" in cmd:
            if not cmd.startswith("kubectl get pods -l"): # Allow pipe/grep if harmless, but better block chain commands
                return True, "Blocked: Chained commands or pipeline characters detected, violating shell safety policy."
                
    return False, "Remediation policy cleared."
