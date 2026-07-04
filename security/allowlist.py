import re

# Allowlisted environments
ALLOWLISTED_ENVIRONMENTS = ["dev", "staging", "prod"]

# Allowlisted kubectl commands (safe regex patterns)
# 1. Enforces resource names start with alphanumeric character to prevent flag hijacking (e.g. resource name "--all")
# 2. Limits scale replicas to a single digit [1-9] to prevent scheduler Denial of Service (DoS)
# 3. Limits log tail length to 1-3 digits to prevent memory exhaustion
SAFE_KUBECTL_PATTERNS = [
    r"^kubectl rollout undo deployment/[a-zA-Z0-9][\w\-]*$",
    r"^kubectl scale deployment [a-zA-Z0-9][\w\-]* --replicas=[1-9]$",
    r"^kubectl describe pod [a-zA-Z0-9][\w\-]*$",
    r"^kubectl get pods( -l [a-zA-Z0-9][\w\-]*=[a-zA-Z0-9][\w\-]*)?$",
    r"^kubectl logs deployment/[a-zA-Z0-9][\w\-]*( --tail=\d{1,3})?$"
]

# Allowlisted terraform commands
# Limits spec output file names to alphanumeric strings to prevent path traversal injections
SAFE_TERRAFORM_PATTERNS = [
    r"^terraform plan( -out=[a-zA-Z0-9]+)?$",
    r"^terraform apply( -auto-approve)?( [a-zA-Z0-9]+)?$"
]

def is_command_allowlisted(command: str) -> bool:
    """Checks if a command matches any regex in the allowlist."""
    command = command.strip()
    
    # Check kubectl patterns
    if command.startswith("kubectl"):
        return any(re.match(pattern, command) for pattern in SAFE_KUBECTL_PATTERNS)
        
    # Check terraform patterns
    if command.startswith("terraform"):
        return any(re.match(pattern, command) for pattern in SAFE_TERRAFORM_PATTERNS)
        
    return False
