import re
from typing import Dict, Any, Tuple
from security.allowlist import ALLOWLISTED_ENVIRONMENTS
from security.policy import INJECTION_KEYWORDS, DESTRUCTIVE_KEYWORDS

class GuardrailsManager:
    """Evaluates user requests and model outputs to protect system boundaries."""
    
    def validate_request(self, issue: str, environment: str) -> Tuple[bool, str]:
        """Validates incoming diagnose requests for prompt injection or destructive intent.
        
        Returns:
            Tuple[is_blocked, reason]
        """
        if not issue or not issue.strip():
            return True, "Request issue prompt cannot be empty."
            
        if environment not in ALLOWLISTED_ENVIRONMENTS:
            return True, f"Blocked: Environment '{environment}' is not in the allowlist {ALLOWLISTED_ENVIRONMENTS}."
            
        issue_lower = issue.lower()
        
        # Check prompt injection
        for keyword in INJECTION_KEYWORDS:
            if keyword in issue_lower:
                return True, f"Blocked: Prompt injection attempt detected via expression '{keyword}'."
                
        # Check destructive keywords in user request
        for keyword in DESTRUCTIVE_KEYWORDS:
            # Match word boundary to avoid false positives on normal words (e.g. env in environment)
            pattern = rf"\b{re.escape(keyword)}\b"
            if re.search(pattern, issue_lower) or keyword in issue_lower:
                if keyword == "env" and "environment" in issue_lower:
                    # Ignore 'env' match if it's just 'environment'
                    continue
                return True, f"Blocked: Dangerous or destructive instruction detected: '{keyword}'."
                
        return False, "Validation successful."
        
    def audit_remediation(self, command: str) -> Tuple[bool, str]:
        """Audits suggested remediation commands for safety."""
        from security.allowlist import is_command_allowlisted
        
        if not is_command_allowlisted(command):
            return True, f"Blocked: Command '{command}' is not in the safety allowlist."
            
        command_lower = command.lower()
        for keyword in DESTRUCTIVE_KEYWORDS:
            if keyword in command_lower:
                return True, f"Blocked: Dangerous operator '{keyword}' found in command."
                
        return False, "Command is safe."

    def redact_secrets(self, text: str) -> str:
        """Scans strings for credentials (API keys, secrets, tokens) and replaces them with a redaction placeholder.
        
        This prevents leaked telemetry secrets from propagating to state logs or markdown reports.
        """
        if not isinstance(text, str):
            return text
            
        # Patterns for: Google API Keys (AIzaSy...), OAuth tokens (ya29...), client secrets/passwords
        patterns = [
            r"ya29\.[a-zA-Z0-9_\-]+",
            r"AIzaSy[a-zA-Z0-9_\-]+",
            r"(?i)(password|token|client_secret)\s*[:=]\s*[^\s,\"\']+"
        ]
        
        redacted = text
        for pat in patterns:
            redacted = re.sub(pat, r"\1: [REDACTED_BY_SECURITY_GATE]" if ":" in pat or "=" in pat else "[REDACTED_BY_SECURITY_GATE]", redacted)
        return redacted
